SELECT DISTINCT Battery_Part_No as part, Assembly_Line_Number
FROM Assembly_New
WHERE CAST(Created_Date AS DATE) = CAST(:startDate AS DATE)
  AND Assembly_Line_Number  LIKE '%' + CAST((:Linename - 4) AS VARCHAR) AND shift like  :shift 