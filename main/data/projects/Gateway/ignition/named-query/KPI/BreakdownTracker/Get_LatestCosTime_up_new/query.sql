SELECT TOP 1
    Time_Stamp,
    CASE
        WHEN CAST(Time_Stamp AS TIME) >= '06:10:00' AND CAST(Time_Stamp AS TIME) < '14:10:00' THEN 'A'
        WHEN CAST(Time_Stamp AS TIME) >= '14:10:00' AND CAST(Time_Stamp AS TIME) < '22:10:00' THEN 'B'
        ELSE 'C'
    END AS Shift
FROM  {tableName} 
ORDER BY Time_Stamp DESC