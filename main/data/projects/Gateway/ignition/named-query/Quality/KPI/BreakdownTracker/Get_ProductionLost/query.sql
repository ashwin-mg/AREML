SELECT 
    CASE 
        WHEN COALESCE(SUM(dt.downtimeseconds), 0) = 0 THEN
            -- Downtime / std cycle time from the record
            CAST(
                DATEDIFF(SECOND, MAX(dt.starttime), GETDATE())  
                / NULLIF(MAX(dt.stdcycletime), 0)  -- Avoid divide-by-zero
                AS FLOAT
            )
        ELSE 
            SUM(dt.productionlost)
    END AS TotalProductionLost,

    CASE 
        WHEN COALESCE(SUM(dt.downtimeseconds), 0) = 0 THEN
            -- Downtime is seconds between latest starttime and now
            DATEDIFF(SECOND, MAX(dt.starttime), GETDATE())
        ELSE 
            COALESCE(SUM(dt.downtimeseconds), 0)
    END AS TotalDowntimeSeconds

FROM downtimetracker dt
JOIN line l 
    ON dt.linekey = l.linekey
    AND l.lineId = :tableName
WHERE dt.entrytimestamp > :shiftStart and dt.DowntimeSeconds>=300;
