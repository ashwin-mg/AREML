SELECT DISTINCT Battery_Part_No as part, Assembly_Line_Number
FROM Assembly_New
WHERE Created_Date >= :startDate 
  AND Assembly_Line_Number  LIKE '%' + CAST((:Linename - 4) AS VARCHAR)