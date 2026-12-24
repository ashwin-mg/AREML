SELECT [ID]
      ,[plant]
      ,[section]
      ,[line]
      ,[from_variant]
      ,[to_variant]
      ,[changed_By]
      ,[EntryTimestamp]
      ,[endTime]
  FROM [dbo].[ChangeOver_SOP_Logs]
  WHERE line = :line 
  AND endTime IS NULL
  ORDER BY ID DESC