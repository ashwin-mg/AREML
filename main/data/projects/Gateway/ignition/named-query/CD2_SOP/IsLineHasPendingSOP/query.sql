SELECT [ID]
      ,[plant]
      ,[line]
      ,[machine]
      ,[changed_By]
      ,[next_mold]
      ,[next_item_code]
  FROM [dbo].[CD2_ChangeOver_SOP_Logs]
  WHERE line = :line AND machine =   :machine 
  AND endTime IS NULL
  ORDER BY ID DESC