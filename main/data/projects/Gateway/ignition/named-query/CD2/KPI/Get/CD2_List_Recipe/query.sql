 select top 1 Mold_Name as recipes
  from  {tableName} 
  where Mold_Name is not null
  order by Time_Stamp desc
