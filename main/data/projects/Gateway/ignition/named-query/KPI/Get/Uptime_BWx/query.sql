DECLARE @col SYSNAME;
DECLARE @sql NVARCHAR(MAX);
DECLARE @table_name SYSNAME = '{tableName}'; 
DECLARE @startDate DATETIME = :startDate;    

-- Determine which column to use for speed
IF COL_LENGTH(@table_name, 'convy_speed') IS NOT NULL
    SET @col = 'convy_speed';
ELSE
    SET @col = 'Bunch_wt_op';

-- Dynamic SQL
SET @sql = N'
WITH Ordered AS (
    SELECT 
        [Datetime],
        CAST(Bunch_wt_op AS FLOAT) AS Bunch_wt_op,
        ' + QUOTENAME(@col) + N' AS Conveyor_Speed,
        LEAD([Datetime]) OVER (ORDER BY [Datetime] ASC) AS NextTime
    FROM ' + QUOTENAME(@table_name) + N'
    WHERE [Datetime] > @startDate
),
DowntimeCalc AS (
    SELECT 
        [Datetime],
        NextTime,
        Conveyor_Speed,
        CASE 
            WHEN Conveyor_Speed = 0 AND NextTime IS NOT NULL THEN DATEDIFF(SECOND, [Datetime], NextTime)
            WHEN NextTime IS NOT NULL AND DATEDIFF(SECOND, [Datetime], NextTime) > 120 THEN DATEDIFF(SECOND, [Datetime], NextTime)
            ELSE 0
        END AS DowntimeSegment
    FROM Ordered
),
BaseCalc AS (
    SELECT 
        SUM(DowntimeSegment) AS DowntimeSeconds_Internal,
        MAX([Datetime]) AS LastUpdatedTime,
        DATEDIFF(SECOND, CAST(@startDate AS DATETIME), GETDATE()) AS TotalSeconds,
        COUNT(*) AS RecordCount
    FROM DowntimeCalc
)
SELECT 
    TotalSeconds,
    CASE 
        -- no records at all
        WHEN RecordCount = 0 THEN TotalSeconds
        -- add final gap if > 2 minutes
        WHEN DATEDIFF(SECOND, LastUpdatedTime, GETDATE()) > 120
            THEN DowntimeSeconds_Internal + DATEDIFF(SECOND, LastUpdatedTime, GETDATE())
        ELSE DowntimeSeconds_Internal
    END AS DowntimeSeconds,
    TotalSeconds -
    CASE 
        WHEN RecordCount = 0 THEN TotalSeconds
        WHEN DATEDIFF(SECOND, LastUpdatedTime, GETDATE()) > 120
            THEN DowntimeSeconds_Internal + DATEDIFF(SECOND, LastUpdatedTime, GETDATE())
        ELSE DowntimeSeconds_Internal
    END AS UptimeSeconds
FROM BaseCalc;
';

EXEC sp_executesql @sql, 
    N'@startDate DATETIME', 
    @startDate = @startDate;
