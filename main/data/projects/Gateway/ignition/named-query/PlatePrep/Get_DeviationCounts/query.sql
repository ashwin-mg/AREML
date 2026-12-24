SELECT
    COUNT(
        CASE
            WHEN Production_Count >= :maxStdPPM * 1.10
            THEN 1
        END
    ) AS Deviation_GT_10,
    COUNT(
        CASE
            WHEN Production_Count >= :maxStdPPM * 1.05
             AND Production_Count < :maxStdPPM * 1.10
            THEN 1
        END
    ) AS Deviation_5_TO_10,
    COUNT(
        CASE
            WHEN Production_Count >= :maxStdPPM * 1.05
            THEN 1
        END
    ) AS Total_Deviation_Count
FROM PLP_Catcher_Production_1Min
WHERE LOWER(Running_Type) = LOWER(:recipetype)
  AND LOWER(REPLACE(REPLACE(Line, '_', ''), ' ', '')) = LOWER(REPLACE(REPLACE(:line, '_', ''), ' ', ''))
  AND CAST(Shift_Date AS DATE) = CAST(:startDate AS DATE)
  AND Shift = :shift
  AND LOWER(Process_Name) = LOWER(:processName)