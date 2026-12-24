WITH RankedPerformance AS (
  SELECT
    l.linename AS line,
    shift,
    performance,actualproduction, targetproduction,
    CAST(starttime AS DATE) AS performance_date,
    ROW_NUMBER() OVER (PARTITION BY s.linekey ORDER BY performance DESC) AS rn
  FROM shift_performance s left join line l on s.linekey = l.linekey 
  WHERE 
  starttime >= DATEADD(MONTH, DATEDIFF(MONTH, 0, GETDATE()) - 1, 0)  -- first day of previous month
    AND starttime < DATEADD(MONTH, DATEDIFF(MONTH, 0, GETDATE()), 0)
)
SELECT
  line,
  shift,
  performance,actualproduction, targetproduction,
  performance_date
FROM RankedPerformance
WHERE rn = 1
ORDER BY line;