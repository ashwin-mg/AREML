SELECT 
    COUNT(*) AS total_rows,
    COUNT(CASE WHEN sl.endDatetime IS NOT NULL THEN 1 END) AS completed_rows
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
   AND sl.sop_log_id = :sopId
   AND sl.phase_log_id = :phaseId
 
WHERE 
    p.sop_id = :sopId
    AND p.id = :phaseId
    AND s.Changeover_Type = mm.ChangeOver_Type
    and mm.enabled = 1
    AND s.enabled = 1;