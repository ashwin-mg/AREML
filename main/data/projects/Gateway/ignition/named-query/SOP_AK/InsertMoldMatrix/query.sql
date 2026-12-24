IF NOT EXISTS
(
    SELECT 1
    FROM [dbo].[Mold_Matrix_Abd2]
    WHERE Changeover_Type = :ChangeOver_Type
      AND Mold_From = :Mold_From
      AND Mold_To = :Mold_To
      AND enabled = 1
)
BEGIN
    INSERT INTO [dbo].[Mold_Matrix_Abd2]
    (
        Changeover_Type,
        enabled,
        Mold_From,
        Mold_To
    )
    VALUES
    (
        :ChangeOver_Type,
        1,
        :Mold_From,
        :Mold_To
    );

    SELECT
        'Inserted' AS Status,
        'Mold Matrix inserted successfully.' AS Message;
END
ELSE
BEGIN
    SELECT
        'Already Present' AS Status,
        'This Mold Matrix already exists.' AS Message;
END