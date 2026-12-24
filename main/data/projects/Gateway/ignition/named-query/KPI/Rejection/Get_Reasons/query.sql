SELECT TOP 3
    f.FaultCode AS Reason,
    dt.DowntimeSeconds AS Downtime
FROM DowntimeTracker dt
LEFT JOIN FaultCodes f
    ON dt.FaultCode = f.FaultKey
WHERE dt.LineKey = :Linekey
	And dt.Shift = :Shift
	AND dt.StartTime >= :startTime   
	AND dt.StartTime < :endTime 
ORDER BY dt.DowntimeSeconds DESC;