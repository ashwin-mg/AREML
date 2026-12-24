SELECT
	SUM(CASE WHEN losstype = 'Electrical Breakdown (EMBD)' THEN DowntimeSeconds/60 ELSE 0 END) AS [Electrical Breakdown (EMBD)],
	SUM(CASE WHEN losstype = 'JH' THEN DowntimeSeconds/60 ELSE 0 END) AS [JH],
	SUM(CASE WHEN losstype = 'Lack of Input' THEN DowntimeSeconds/60 ELSE 0 END) AS [Lack of Input],
	SUM(CASE WHEN losstype = 'Loss ' THEN DowntimeSeconds/60 ELSE 0 END) AS [Loss ],
	SUM(CASE WHEN losstype = 'Material handling' THEN DowntimeSeconds/60 ELSE 0 END) AS [Material handling],
	SUM(CASE WHEN losstype = 'Equipment(M&A)' THEN DowntimeSeconds/60 ELSE 0 END) AS [Equipment(M_A)], 
	SUM(CASE WHEN losstype = 'Tooling(M&A)' THEN DowntimeSeconds/60 ELSE 0 END) AS [Tooling(M_A)],
	SUM(CASE WHEN losstype = 'Mechanical Breakdown (MMBD)' THEN DowntimeSeconds/60 ELSE 0 END) AS [Mechanical Breakdown (MMBD)],
	SUM(CASE WHEN losstype = 'No schedule' THEN DowntimeSeconds/60 ELSE 0 END) AS [No schedule],
	SUM(CASE WHEN losstype = 'Others' THEN DowntimeSeconds/60 ELSE 0 END) AS [Others],
	SUM(CASE WHEN losstype = 'PM' THEN DowntimeSeconds/60 ELSE 0 END) AS [PM],
	SUM(CASE WHEN losstype = 'Power Cut' THEN DowntimeSeconds/60 ELSE 0 END) AS [Power Cut],
	SUM(CASE WHEN losstype = 'Process Adjustment' THEN DowntimeSeconds/60 ELSE 0 END) AS [Process Adjustment],
	SUM(CASE WHEN losstype = 'Shift Handover' THEN DowntimeSeconds/60 ELSE 0 END) AS [Shift Handover],
	SUM(CASE WHEN losstype = 'Trials' THEN DowntimeSeconds/60 ELSE 0 END) AS [Trials],
	SUM(CASE WHEN losstype = 'Utilities' THEN DowntimeSeconds/60 ELSE 0 END) AS [Utilities],
	SUM(CASE WHEN losstype = 'Weekly service' THEN DowntimeSeconds/60 ELSE 0 END) AS [Weekly service],
	SUM(CASE WHEN losstype IS NULL THEN DowntimeSeconds/60 ELSE 0 END) AS [Unknown],
	SUM(CASE WHEN losstype = 'Varient Change' THEN DowntimeSeconds/60 ELSE 0 END) AS [Varient Change Time],
	SUM(CASE WHEN losstype = 'Mould Change' THEN DowntimeSeconds/60 ELSE 0 END) AS [Mould Change Time],
	COUNT(CASE WHEN losstype = 'Varient Change' THEN 1 END) AS [Varient Change],
	COUNT(CASE WHEN losstype = 'Mould Change' THEN 1 END)  AS [Mould Change]
FROM DowntimeTracker dt
WHERE Starttime >= :startTime
	AND Starttime <=  :endTime 
	AND Shift = :shift 
	AND LineKey = :lineKey AND dt.DowntimeSeconds >= 120 
	
	--added by AK 31/01/2026 counterlocking the logic for donwtime split.
	and (dt.parent is not null or dt.downtimeid not in (select parent from downtimetracker where parent is not null))