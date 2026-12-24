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
            WHEN COUNT(*) = SUM(CASE WHEN endDatetime IS NOT NULL THEN 1 ELSE 0 END)
            THEN 1
            ELSE 0
        END AS AllPreviousStepsCompleted
    FROM base
    CROSS JOIN max_order
    WHERE StepOrder < MaxStepOrder
)
 
SELECT
    b.*,
    CASE
        -- All phases before the last are always enabled
        WHEN b.StepOrder < mo.MaxStepOrder THEN 1
 
        -- Last phase is enabled only when all previous steps are completed
        WHEN ps.AllPreviousStepsCompleted = 1 THEN 1
 
        -- Otherwise keep the last phase disabled
        ELSE 0
    END AS stepEnabled
 
FROM base b
CROSS JOIN max_order mo
CROSS JOIN previous_steps_status ps
 
ORDER BY
    b.StepOrder,
    b.stepID;