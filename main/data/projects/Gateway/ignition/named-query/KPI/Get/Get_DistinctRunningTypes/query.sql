SELECT DISTINCT([Running_Type]) AS label, Running_Type AS value
FROM [PLP_Catcher_Production_1Min]
WHERE Line =  :line  AND Shift_Date =  CAST(:shiftStart AS Date) AND Shift =  :shift 