SELECT 
    SUM(rt.RejectionCount) AS TotalRejectionCount,
    rt.RejectType ,
    rt.faultCode, 
    rt.station 
FROM [AREML].[dbo].[RejectionTracker] rt
INNER JOIN [AREML].[dbo].[Line] L
    ON rt.LineKey = L.LineKey
WHERE 
    rt.[Date] = CAST(:shiftDate AS DATE) 
    AND L.LineKey = :lineKey
    AND rt.Shift = :shift
GROUP BY rt.RejectType,rt.faultCode,rt.station,rt.LineKey