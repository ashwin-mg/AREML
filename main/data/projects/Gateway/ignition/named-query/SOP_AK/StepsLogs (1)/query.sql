SELECT 
    p.id as phaseLogID,
    p.sop_id AS sopId,        -- ✅ Alias added
    p.phase as phase,
    p.Duration as duration,
    s.step,
    s.ID as stepID,
    s.standard_Time_Mins,
    sl.startDatetime,
    sl.endDatetime
FROM phase_logs p
INNER JOIN changeoverstandardsteps s 
    ON p.phase = s.phase
LEFT JOIN step_logs sl 
    ON s.id = sl.step_id 
   AND sl.sop_log_id = :sopId
WHERE 
    p.sop_id = :sopId

