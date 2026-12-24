SELECT DISTINCT Running_Type AS part
FROM PLP_Catcher_Production_1Min
WHERE Lower(Process_Name) = lower('Catcher')
AND CAST(Shift_Date AS Date) = CAST(:Date AS Date)
AND Shift = :Shift
AND LOWER(REPLACE(REPLACE(Line, '_', ''), ' ', '')) =
    LOWER(REPLACE(REPLACE(:LineName, '_', ''), ' ', ''))