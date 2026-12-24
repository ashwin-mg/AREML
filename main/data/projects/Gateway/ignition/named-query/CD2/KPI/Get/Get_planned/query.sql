SELECT
    SUM(DATEDIFF(MINUTE,
                 CASE WHEN StartTime < GETDATE() THEN GETDATE() ELSE StartTime END,
                 CASE WHEN EndTime > GETDATE() THEN GETDATE() ELSE EndTime END
                )
        ) AS PlannedDowntimeMinutes
FROM
    [areml].[dbo].[CD2_DowntimeTracker]
WHERE
    DowntimeType = 'Unplanned'
    AND LineKey = 
        CASE 
            WHEN :LineName = 'L00' THEN 1
            WHEN :LineName = 'L01' THEN 2
            WHEN :LineName = 'L02' THEN 3
            WHEN :LineName = 'L03' THEN 4
            WHEN :LineName = 'L04' THEN 5
            WHEN :LineName = 'L05' THEN 6
            WHEN :LineName = 'L06' THEN 7
            WHEN :LineName = 'L07' THEN 8
            WHEN :LineName = 'L08' THEN 9
            WHEN :LineName = 'L09' THEN 10
        END
    AND StartTime <= GETDATE()
    AND EndTime >= GETDATE();
