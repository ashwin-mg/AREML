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
 
    INNER JOIN ChangeOver_SOP_Logs cl
        ON p.sop_id = cl.ID
 
    INNER JOIN Mold_Matrix_Abd2 mm
        ON cl.from_variant = mm.Mold_From
        AND cl.to_variant = mm.Mold_To
        AND mm.enabled = 1
 
    INNER JOIN ChangeOverStandardSteps s
        ON p.phase = s.phase
        AND s.Changeover_Type = mm.ChangeOver_Type
        AND s.enabled = 1
 
    LEFT JOIN
    (
        SELECT
            sop_log_id,
            step_id,
            MAX(startDatetime) AS startDatetime,
            MAX(endDatetime) AS endDatetime
        FROM step_logs
        GROUP BY
            sop_log_id,
            step_id
    ) sl
        ON sl.step_id = s.ID
        AND sl.sop_log_id = cl.ID
 
    WHERE
        p.sop_id = :sopId
),
 
distinct_steps AS
(
    SELECT
        b.*,
        ROW_NUMBER() OVER (
            PARTITION BY b.stepID
            ORDER BY
                b.StepOrder,
                b.startDatetime DESC
        ) AS rn
    FROM base b
),
 
filtered_base AS
(
    SELECT *
    FROM distinct_steps
    WHERE rn = 1
),
 
max_order AS
(
    SELECT
        MAX(StepOrder) AS MaxStepOrder
    FROM filtered_base
),
 
previous_steps_status AS
(
    SELECT
        CASE
            WHEN COUNT(*) = 0 THEN 1
 
            WHEN COUNT(*) =
                 SUM(
                     CASE
                         WHEN endDatetime IS NOT NULL THEN 1
                         ELSE 0
                     END
                 )
            THEN 1
 
            ELSE 0
        END AS AllPreviousStepsCompleted
 
    FROM filtered_base
    CROSS JOIN max_order
    WHERE StepOrder < MaxStepOrder
)
 
SELECT
    b.phaseLogID,
    b.sopId,
    b.phase,
    b.Duration,
    b.StepOrder,
    b.step,
    b.stepID,
    b.standard_Time_Mins,
    b.operator,
    b.startDatetime,
    b.endDatetime,
    b.ChangeOver_Type,
 
    CASE
        WHEN b.StepOrder < mo.MaxStepOrder THEN 1
        WHEN ps.AllPreviousStepsCompleted = 1 THEN 1
        ELSE 0
    END AS stepEnabled
 
FROM filtered_base b
 
CROSS JOIN max_order mo
CROSS JOIN previous_steps_status ps
 
ORDER BY
    b.StepOrder,
    b.stepID;