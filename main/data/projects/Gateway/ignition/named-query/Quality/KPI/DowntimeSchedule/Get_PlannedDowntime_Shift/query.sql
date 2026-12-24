SELECT 
    CASE 
        WHEN CHARINDEX('(', type) > 0 
        THEN LTRIM(RTRIM(LEFT(type, CHARINDEX('(', type) - 1)))
        ELSE LTRIM(RTRIM(type))
    END AS 'type', 
    [{shift}] AS dt
FROM downtimeschedule
WHERE actiondate = CASE
    WHEN :shiftStr = 'A' THEN DATEADD(day, -1, CAST(GETDATE() AS DATE))
    ELSE CAST(GETDATE() AS DATE)
END
AND line = :line 
AND enable = 1
