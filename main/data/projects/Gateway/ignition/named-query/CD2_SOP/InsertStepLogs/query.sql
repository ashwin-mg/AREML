INSERT INTO CD2_step_logs
(
    changeovertype_id,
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
FROM CD2_ChangeoverType_Logs pl
WHERE pl.ID = :phase_log_id;
