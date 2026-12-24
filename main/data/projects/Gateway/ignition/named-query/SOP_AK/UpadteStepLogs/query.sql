UPDATE [dbo].[step_logs]
SET endDatetime = GETDATE()
WHERE phase_log_id = :phase_log_id
  AND step_id = :step_id
  AND endDatetime IS NULL;
