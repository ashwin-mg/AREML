WITH AllMachines AS
(
	SELECT 5 AS LineKey, UID, Time_Stamp, Production_On, Auto_On
	FROM Assy_COS_L1
	WHERE Time_Stamp >= :starttime
	
	UNION ALL
	
	SELECT 6, UID, Time_Stamp, Production_On, Auto_On
	FROM Assy_COS_L2
	WHERE Time_Stamp >= :starttime
	
	UNION ALL
	
	SELECT 7, UID, Time_Stamp, Production_On, Auto_On
	FROM Assy_COS_L3
	WHERE Time_Stamp >= :starttime
	
	UNION ALL
	
	SELECT 8, UID, Time_Stamp, Production_On, Auto_On
	FROM Assy_COS_L4
	WHERE Time_Stamp >= :starttime
	
	UNION ALL
	
	SELECT 9, UID, Time_Stamp, Production_On, Auto_On
	FROM Assy_COS_L5
	WHERE Time_Stamp >= :starttime
	
	UNION ALL
	
	SELECT 10, UID, Time_Stamp, Production_On, Auto_On
	FROM Assy_COS_L6
	WHERE Time_Stamp >= :starttime
	
	UNION ALL
	
	SELECT 11, UID, Time_Stamp, Production_On, Auto_On
	FROM Assy_COS_L7
	WHERE Time_Stamp >= :starttime
	
	UNION ALL
	
	SELECT 12, UID, Time_Stamp, Production_On, Auto_On
	FROM Assy_COS_L8
	WHERE Time_Stamp >= :starttime
),
MachineStatus AS
(
    SELECT
        LineKey,
        UID,
        Time_Stamp,
        CASE
            WHEN Production_On = 1 AND Auto_On = 1 THEN 'Running'
            ELSE 'Down'
        END AS Status
    FROM AllMachines
),
StatusChanges AS
(
    SELECT
        LineKey,
        UID,
        Time_Stamp,
        Status,
        LAG(Status) OVER (PARTITION BY LineKey ORDER BY UID) AS PrevStatus
    FROM MachineStatus
),
DownStarts AS
(
    SELECT
        LineKey,
        Time_Stamp AS StartTime,
        ROW_NUMBER() OVER (PARTITION BY LineKey ORDER BY Time_Stamp) AS RN
    FROM StatusChanges
    WHERE Status = 'Down'
      AND (PrevStatus = 'Running' OR PrevStatus IS NULL)
),
DownEnds AS
(
    SELECT
        LineKey,
        Time_Stamp AS EndTime,
        ROW_NUMBER() OVER (PARTITION BY LineKey ORDER BY Time_Stamp) AS RN
    FROM StatusChanges
    WHERE Status = 'Running'
      AND PrevStatus = 'Down'
),
SourceDowntime AS
(
    SELECT
        s.LineKey,
        s.StartTime,
        e.EndTime
    FROM DownStarts s
    LEFT JOIN DownEnds e
        ON s.LineKey = e.LineKey
       AND s.RN = e.RN
)
SELECT
    (s.LineKey-4) AS Line,
    s.StartTime,
    s.EndTime,
    DATEDIFF(SECOND, s.StartTime, s.EndTime) AS Duration
FROM SourceDowntime s
LEFT JOIN DowntimeTracker d
    ON d.LineKey = s.LineKey
   AND (
        ABS(DATEDIFF(SECOND, d.StartTime, s.StartTime)) <= 2
        OR
        (
            d.EndTime IS NOT NULL
            AND s.EndTime IS NOT NULL
            AND ABS(DATEDIFF(SECOND, d.EndTime, s.EndTime)) <= 2
        )
   )
WHERE d.DowntimeID IS NULL 
	AND s.EndTime IS NOT NULL
ORDER BY s.LineKey, s.StartTime;