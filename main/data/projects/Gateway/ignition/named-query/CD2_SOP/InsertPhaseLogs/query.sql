INSERT INTO CD2_ChangeoverType_Logs
(
    SOP_ID,
    Changeover_Type,
    Standard_Time_Mins,
    StepOrder,
    EntryTimestamp,
    Username
)
SELECT
    :SOP_ID,
    Changeover_Type,
    Standard_Time_Mins,
    Step_Order,
    GETDATE(),
    :Username
FROM CD2_ChangeoverStandardTypes
WHERE enabled = 1
  AND Changeover_Type IN (
      SELECT LTRIM(RTRIM(value))
      FROM STRING_SPLIT(:Types, ',')
  )
ORDER BY Step_Order;