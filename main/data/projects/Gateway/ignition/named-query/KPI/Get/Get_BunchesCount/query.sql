SELECT COUNT(*) AS BunchesProduced
FROM  {table} 
WHERE Datetime BETWEEN  :shiftStart  AND  :shiftEnd 