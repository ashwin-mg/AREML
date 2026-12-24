IF NOT EXISTS
(
    SELECT 1
    FROM [CD2_ChangeoverStandardSteps]
    WHERE Changeover_Type = :Changeover
      AND Step = :Step
      AND ID <> :ID
      AND Enabled = 1
)
BEGIN
    UPDATE [CD2_ChangeoverStandardSteps]
    SET
        Changeover_Type = :Changeover,
        enabled = 1,
        Step = :Step,
        Operator = :Operator,
        Standard_Time_Mins = :Standard_Time_Mins
    WHERE ID = :ID;
 
    SELECT
        'Updated' AS Status,
        'Step updated successfully.' AS Message;
END
ELSE
BEGIN
    SELECT
        'Already Present' AS Status,
        'This step already exists for the selected Changeover Type.' AS Message;
END