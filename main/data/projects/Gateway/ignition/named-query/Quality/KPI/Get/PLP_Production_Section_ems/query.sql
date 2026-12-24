DECLARE @today DATE = CAST(GETDATE() AS DATE);
DECLARE @preDay DATE = DATEADD(DAY, -1, @today);

-- Combine all rows from the tables
SELECT SUM(bunch_qty) AS totalCount
FROM (
    SELECT time, SUM(CAST(bunch_qty AS FLOAT)) AS bunch_qty
    FROM abd2_bw1
    WHERE (CAST(datetime AS DATE) = @preDay AND time >= '22:00:00')
       OR (CAST(datetime AS DATE) = @today AND time < '22:00:00')
    GROUP BY time

    UNION ALL

    SELECT time, SUM(CAST(bunch_qty AS FLOAT))
    FROM abd2_bw2
    WHERE (CAST(datetime AS DATE) = @preDay AND time >= '22:00:00')
       OR (CAST(datetime AS DATE) = @today AND time < '22:00:00')
    GROUP BY time

    UNION ALL

    SELECT time, SUM(CAST(bunch_qty AS FLOAT))
    FROM abd2_bw3
    WHERE (CAST(datetime AS DATE) = @preDay AND time >= '22:00:00')
       OR (CAST(datetime AS DATE) = @today AND time < '22:00:00')
    GROUP BY time

    UNION ALL

    SELECT time, SUM(CAST(bunch_qty AS FLOAT))
    FROM abd2_bw4
    WHERE (CAST(datetime AS DATE) = @preDay AND time >= '22:00:00')
       OR (CAST(datetime AS DATE) = @today AND time < '22:00:00')
    GROUP BY time
) AS combined;
