SELECT
    Datetime AS time_stamp,
    Cycle_time AS cycle_time
FROM
   [DAQs].[dbo].{entity}
WHERE Datetime >= :shiftStart and Datetime <= :shiftEnd
ORDER BY Datetime;