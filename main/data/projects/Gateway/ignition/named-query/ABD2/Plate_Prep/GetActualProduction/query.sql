SELECT
    SUM(Production_Count) AS Total_Production,
    COUNT(*) AS Production_Minutes
FROM PLP_Catcher_Production_1Min
WHERE LOWER(REPLACE(REPLACE(Line, '_', ''), ' ', '')) =
      LOWER(REPLACE(REPLACE(:lineName, '_', ''), ' ', ''))
  AND CAST(Shift_Date AS DATE) =
      CAST(:shiftDate AS DATE)
  AND Shift = :shift
  AND LOWER(Process_Name) = LOWER(:processName)
  AND Production_Count <> 0