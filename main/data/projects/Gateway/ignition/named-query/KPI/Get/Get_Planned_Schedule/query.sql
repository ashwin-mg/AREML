SELECT 
    SUM(A) AS A,
    SUM(B) AS B,
    SUM(C) AS C
FROM (
    SELECT TOP 1 A, B, C
    FROM DowntimeSchedule
    WHERE type = 'PM' AND Line = :Line
    ORDER BY entrytimestamp DESC

    UNION ALL

    SELECT TOP 1 A, B, C
    FROM DowntimeSchedule
    WHERE type = 'No Schedule' AND Line = :Line
    ORDER BY entrytimestamp DESC
) t