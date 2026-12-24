WITH topData AS (
    SELECT TOP 1 t.datetime AS dt
    FROM {tablename} t
    WHERE t.Convy_Speed <> 0
      AND t.datetime BETWEEN :startTime AND :endTime
    ORDER BY t.datetime DESC
)
SELECT CASE 
           WHEN DATEDIFF(SECOND, dt, GETDATE()) > 300 THEN 'Down'
           ELSE 'running'
       END AS status
FROM topData;
