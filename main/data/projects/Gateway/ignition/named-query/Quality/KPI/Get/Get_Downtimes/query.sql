WITH 
unPlanned AS (
    SELECT SUM(DowntimeSeconds) AS Unplanned_downtime
    FROM DowntimeTracker dt
    LEFT JOIN Line l ON dt.LineKey = l.LineKey
    WHERE DowntimeType = 'Unplanned' and StartTime > :shiftstart 
    and l.LineID =  :line_key 
),
planned AS (
    SELECT SUM(DowntimeSeconds) AS Planned_downtime
    FROM DowntimeTracker dt
    LEFT JOIN Line l ON dt.LineKey = l.LineKey
    WHERE DowntimeType = 'Planned' and StartTime > :shiftstart  
    and L.LineID =  :line_key 
)
SELECT 
    ISNULL(pl.Planned_downtime,0) as 'planned downtime',
    ISNULL(upl.Unplanned_downtime,0) as 'UnPlanned downtime'
FROM 
    planned pl,
    unPlanned upl;