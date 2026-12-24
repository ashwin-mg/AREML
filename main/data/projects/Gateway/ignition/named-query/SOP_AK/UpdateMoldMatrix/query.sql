IF NOT EXISTS
(
    SELECT 1
    FROM [dbo].[Mold_Matrix_Abd2]
    WHERE ChangeOver_Type = :ChangeOver_Type
      AND Mold_From = :Mold_From
      AND Mold_To = :Mold_To
      AND Enabled = 1
      AND Id <> :Id
)
BEGIN
    UPDATE [dbo].[Mold_Matrix_Abd2]
    SET
        Mold_From = :Mold_From,
        Mold_To = :Mold_To,
        ChangeOver_Type = :ChangeOver_Type,
        enabled = 1
    WHERE Id = :Id;
    SELECT
        'Updated' AS Status,
        'Mold Matrix updated successfully.' AS Message;
END
ELSE
BEGIN
    SELECT
        'Already Present' AS Status,
        'This Mold Matrix already exists.' AS Message;
END
 