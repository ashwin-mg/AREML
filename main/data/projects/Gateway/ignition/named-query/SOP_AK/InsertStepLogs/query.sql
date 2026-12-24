INSERT INTO [dbo].[step_logs]
(
    phase_log_id,
    sop_log_id,
    step_id,
    startDatetime,
    username,
    entrytimestamp
)
SELECT 
    pl.ID,
    pl.SOP_ID,
    :step_id,
    :startDatetime,
    :username,
    GETDATE()
FROM Phase_Logs pl
WHERE pl.ID = :phase_log_id;
