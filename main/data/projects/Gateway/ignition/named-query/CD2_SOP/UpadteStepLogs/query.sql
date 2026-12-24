UPDATE CD2_step_logs
SET endDatetime = GETDATE()
WHERE changeovertype_id = :phase_log_id
  AND step_id = :step_id
  AND endDatetime IS NULL;
