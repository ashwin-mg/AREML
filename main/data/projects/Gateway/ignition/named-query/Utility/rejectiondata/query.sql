SELECT RT.RejectionID,RT.EntryTimestamp,RT.RejectType,RT.Station,RT.date, RT.Shift,
rt.[FaultCode],
rt.Batery_PartNumber,
rt.[RejectionCount] AS total_rejects,
rt.Battery_Serial_No,
rt.Status,
rt.[Comments]
FROM [AREML].[dbo].[RejectionTracker] rt
left join Line l on l.LineKey = rt.LineKey
where rt.date >= cast(:startdate As Date) and rt.shift =  :shift 
ORDER BY EntryTimestamp DESC