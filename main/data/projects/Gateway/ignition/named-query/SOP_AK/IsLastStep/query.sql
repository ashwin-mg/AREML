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
    mm.ChangeOver_Type   -- for debugging/visibility
FROM phase_logs p

-- STEP TABLE (filtered later by changeover type)
INNER JOIN changeoverstandardsteps s 
    ON p.phase = s.phase

-- GET SOP LOG DATA
INNER JOIN ChangeOver_SOP_Logs cl
    ON p.sop_id = cl.ID

-- GET CHANGEOVER TYPE FROM MATRIX
INNER JOIN Mold_Matrix_Abd2 mm
    ON cl.from_variant = mm.Mold_From
   AND cl.to_variant = mm.Mold_To

-- STEP LOGS
LEFT JOIN step_logs sl 
    ON s.id = sl.step_id 
   AND sl.sop_log_id = p.sop_id

WHERE 
    p.sop_id = :sopId
    AND s.Changeover_Type = mm.ChangeOver_Type
    AND mm.enabled = 1
    AND s.enabled = 1
    AND sl.endDatetime IS NULL;