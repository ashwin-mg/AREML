UPDATE [dbo].[Mold_Matrix_Abd2]
SET 
    Mold_From = :Mold_From,
    Mold_To = :Mold_To,
    ChangeOver_Type = :ChangeOver_Type,
    enabled = 1 
WHERE 
	 Id =:Id 