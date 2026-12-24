SELECT
    COUNT(CASE WHEN RejectType = 'Group' THEN 1 END) AS [Group],
    COUNT(CASE WHEN RejectType = 'DUF' THEN 1 END) AS [DUF],
    COUNT(CASE WHEN RejectType = 'Plates' AND FaultCode = '+ve Plate' THEN 1 END) AS [+ve Plates],
    COUNT(CASE WHEN RejectType = 'Plates' AND FaultCode = '-ve Plate' THEN 1 END) AS [-ve Plates]
FROM RejectionTracker
WHERE EntryTimestamp >= :startTime
	AND EntryTimestamp <=  :endTime 
	AND LineKey = :lineKey