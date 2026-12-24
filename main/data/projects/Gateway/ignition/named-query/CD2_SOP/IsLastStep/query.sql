
SELECT 
    p.ID AS phaseLogID,
    p.SOP_ID AS sopId,
    p.Changeover_Type AS phase,
    p.Duration,
    p.StepOrder,
    s.step,
    s.ID AS stepID,
    s.standard_Time_Mins,
    s.Operator AS operator,
    sl.startDatetime,
    sl.endDatetime
 
FROM CD2_ChangeoverType_Logs p

-- STEP TABLE (filtered later by changeover type)
INNER JOIN CD2_ChangeoverStandardSteps s 
    ON p.Changeover_Type = s.Changeover_Type

-- STEP LOGS
LEFT JOIN CD2_step_logs sl 
    ON s.id = sl.step_id 
   AND sl.sop_log_id = p.SOP_ID

WHERE 
    p.SOP_ID = :sopId
    AND s.enabled = 1
    AND endDatetime IS NULL;