SELECT RT.RejectionID,RT.EntryTimestamp,RT.RejectType,RT.Station,RT.date, l.LineKey-4 as Line,RT.Shift,
rt.[FaultCode],
rt.Batery_PartNumber,
rt.[RejectionCount] AS total_rejects,
rt.Battery_Serial_No,
rt.Status,
rt.[Comments]
FROM [AREML].[dbo].[RejectionTracker] rt
left join Line l on l.LineKey = rt.LineKey
where rt.date >= '2026-08-29' and rt.date <= '2026-08-31'
ORDER BY EntryTimestamp DESC