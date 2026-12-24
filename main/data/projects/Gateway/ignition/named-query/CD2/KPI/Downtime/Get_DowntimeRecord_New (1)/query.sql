SELECT TOP 1 time_stamp as curr_time FROM {tableName} 
WHERE time_stamp <= :shiftEnd
ORDER BY time_stamp desc