SELECT
    Running_Type,
    COUNT(*) AS Running_Type_Count
FROM PLP_Catcher_Production_1Min
WHERE LOWER(REPLACE(REPLACE(Line, '_', ''), ' ', '')) = LOWER(REPLACE(REPLACE(:line, '_', ''), ' ', ''))
  AND CAST(Shift_Date AS DATE) = CAST(:startDate AS DATE)
  AND Shift = :shift
  AND LOWER(Process_Name) = LOWER(:processName)
GROUP BY
    Running_Type
ORDER BY
    Running_Type;