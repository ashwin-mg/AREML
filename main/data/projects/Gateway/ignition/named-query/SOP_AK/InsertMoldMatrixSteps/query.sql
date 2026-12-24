IF NOT EXISTS
(
    SELECT 1
    FROM [dbo].[ChangeoverStandardSteps]
    WHERE ChangeOver_Type = :ChangeOver_Type
      AND Step = :Step
      AND enabled = 1
)
BEGIN
    INSERT INTO [dbo].[ChangeoverStandardSteps]
    (
        ChangeOver_Type,
        enabled,
        Operator,
        Phase,
        Standard_Time_Mins,
        Step
    )
    VALUES
    (
        :ChangeOver_Type,
        1,
        :Operator,
        :Phase,
        :Standard_Time_Mins,
        :Step
    );

    SELECT
        'Inserted' AS Status,
        'Step inserted successfully.' AS Message;
END
ELSE
BEGIN
    SELECT
        'Already Present' AS Status,
        'Step already exists for this ChangeOver Type.' AS Message;
END