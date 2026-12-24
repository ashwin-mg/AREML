SELECT 
    SUM(rt.RejectionCount) AS CurrentShiftTotal,rt.RejectType
FROM [AREML].[dbo].[RejectionTracker] rt
inner join [AREML].[dbo].[Line] L on rt.LineKey = L.LineKey
WHERE 
    L.LineID = :lineid
    AND rt.entrytimestamp between :shiftStart and :shiftEnd 
GROUP BY rt.RejectType,L.LineID;
