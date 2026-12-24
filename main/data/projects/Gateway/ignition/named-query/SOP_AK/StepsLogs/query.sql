WITH base AS
(
    SELECT
        p.id AS phaseLogID,
        p.sop_id AS sopId,
        p.phase,
        p.Duration,
        p.StepOrder,
        s.step,
        s.ID AS stepID,
        s.standard_Time_Mins,
        s.Operator AS operator,
        sl.startDatetime,
        sl.endDatetime,
        mm.ChangeOver_Type
    FROM phase_logs p
    INNER JOIN changeoverstandardsteps s
        ON p.phase = s.phase
    INNER JOIN ChangeOver_SOP_Logs cl
        ON p.sop_id = cl.ID
    INNER JOIN Mold_Matrix_Abd2 mm
        ON cl.from_variant = mm.Mold_From
       AND cl.to_variant = mm.Mold_To
    LEFT JOIN step_logs sl
        ON s.ID = sl.step_id
       AND sl.sop_log_id = p.sop_id
    WHERE
        p.sop_id = :sopId
        AND s.Changeover_Type = mm.ChangeOver_Type
        AND mm.enabled = 1
        AND s.enabled = 1
),

max_order AS
(
    SELECT MAX(StepOrder) AS MaxStepOrder
    FROM base
),

previous_steps_status AS
(
    SELECT
        CASE
            WHEN COUNT(*) = SUM(
                CASE
                    WHEN endDatetime IS NOT NULL THEN 1
                    ELSE 0
                END
            )
            THEN 1
            ELSE 0
        END AS AllPreviousStepsCompleted
    FROM base
    CROSS JOIN max_order
    WHERE StepOrder < MaxStepOrder
),

final_data AS
(
    SELECT
        b.*,

        CASE
            WHEN b.StepOrder < mo.MaxStepOrder THEN 1
            WHEN ps.AllPreviousStepsCompleted = 1 THEN 1
            ELSE 0
        END AS stepEnabled,

        ROW_NUMBER() OVER (
            PARTITION BY b.stepID
            ORDER BY
                CASE
                    WHEN b.endDatetime IS NOT NULL THEN 0
                    ELSE 1
                END,
                b.StepOrder,
                b.startDatetime DESC
        ) AS rn

    FROM base b
    CROSS JOIN max_order mo
    CROSS JOIN previous_steps_status ps
)

SELECT
    phaseLogID,
    sopId,
    phase,
    Duration,
    StepOrder,
    step,
    stepID,
    standard_Time_Mins,
    operator,
    startDatetime,
    endDatetime,
    ChangeOver_Type,
    stepEnabled
FROM final_data
WHERE rn = 1
ORDER BY
    StepOrder,
    stepID;