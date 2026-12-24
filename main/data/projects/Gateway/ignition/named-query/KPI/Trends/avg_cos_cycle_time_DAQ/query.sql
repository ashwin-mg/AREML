
SELECT
    Datetime AS time_stamp,
    AVG(Cycle_time) OVER (
        ORDER BY Datetime
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS cycle_time
FROM
   [DAQs].[dbo].{entity}
WHERE Datetime >= :shiftStart
ORDER BY Datetime;