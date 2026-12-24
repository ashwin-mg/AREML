WITH base AS (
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
        ON s.id = sl.step_id
       AND sl.sop_log_id = p.sop_id
    WHERE
        p.sop_id = :sopId
        AND s.Changeover_Type = mm.ChangeOver_Type
        AND mm.enabled = 1
        AND s.enabled = 1
),
max_order AS (
    SELECT MAX(StepOrder) AS MaxStepOrder
    FROM base
)

SELECT
    b.*,
    CASE
        WHEN b.StepOrder = mo.MaxStepOrder THEN 0
        ELSE 1
    END AS stepEnabled
FROM base b
CROSS JOIN max_order mo
ORDER BY b.StepOrder, b.stepID;