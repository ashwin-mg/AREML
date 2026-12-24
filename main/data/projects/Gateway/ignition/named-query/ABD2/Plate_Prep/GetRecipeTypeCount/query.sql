SELECT
    Running_Type,
    COUNT(*) AS Running_Type_Count
FROM PLP_Catcher_Production_1Min
WHERE LOWER(REPLACE(REPLACE(Line, '_', ''), ' ', '')) =
      LOWER(REPLACE(REPLACE(:lineName, '_', ''), ' ', ''))
  AND CAST(Shift_Date AS DATE) =
      CAST(:shiftDate AS DATE)
  AND Shift = :shift
  AND LOWER(Process_Name) = LOWER(:processName)
  AND Production_Count <> 0

GROUP BY Running_Type
ORDER BY Running_Type