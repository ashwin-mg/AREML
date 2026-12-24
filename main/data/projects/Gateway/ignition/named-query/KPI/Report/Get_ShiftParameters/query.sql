SELECT *
FROM Production_Data_Shift
WHERE CAST([Date] AS DATE) = CAST(:Date AS DATE)
  AND [Line] = :Line
  AND [Shift] = :Shift;