IF NOT EXISTS
(
    SELECT 1
    FROM [dbo].[ChangeoverStandardSteps]
    WHERE Changeover_Type = :Changeover
      AND Step = :Step
      AND ID <> :ID
      AND enabled = 1
)
BEGIN
    UPDATE [dbo].[ChangeoverStandardSteps]
    SET
        Changeover_Type = :Changeover,
        enabled = 1,
        Step = :Step,
        Phase = :Phase,
        Operator = :Operator,
        Standard_Time_Mins = :Standard_Time_Mins
    WHERE ID = :ID;
    SELECT 'Data Updated Successfully' AS Message;
END
ELSE
BEGIN
    SELECT 'Step is already present' AS Message;
END
 