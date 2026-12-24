SELECT TOP (1000) 
      [Class]
      ,[Sub_Class]
      ,[Category]
      
  FROM [areml].[dbo].[CD2_Recipe_Details]
  where Recipe = :Mold_Name 
