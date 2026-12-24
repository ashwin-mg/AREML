SELECT
    Datetime AS time_stamp,
    Cycle_time AS cycle_time
FROM
   {entity}
WHERE Datetime >= :shiftStart --and Prod = 1
ORDER BY Datetime;