SELECT 
    COUNT(*) AS total_rows,
    COUNT(CASE WHEN sl.endDatetime IS NOT NULL THEN 1 END) AS completed_rows
FROM CD2_ChangeoverType_Logs p
 
INNER JOIN CD2_ChangeoverStandardSteps s 
    ON p.Changeover_Type = s.Changeover_Type
 
INNER JOIN CD2_ChangeOver_SOP_Logs cl
    ON p.SOP_ID = cl.ID

LEFT JOIN CD2_step_logs sl 
    ON s.id = sl.step_id
   AND sl.sop_log_id = :sopId
   AND sl.changeovertype_id =  :changeoverTypeId 
 
WHERE 
    p.SOP_ID = :sopId
    AND p.ID =  :changeoverTypeId 
    AND s.enabled = 1;