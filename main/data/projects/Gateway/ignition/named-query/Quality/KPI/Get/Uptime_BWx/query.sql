DECLARE @col SYSNAME;
DECLARE @sql NVARCHAR(MAX);
DECLARE @table_name SYSNAME = '{tableName}'; 
DECLARE @startDate DATETIME = :startDate;    

IF COL_LENGTH(@table_name, 'convy_speed') IS NOT NULL
    SET @col = 'convy_speed';
ELSE
    SET @col = 'Bunch_wt_op';

SET @sql = N'
WITH Ordered AS (
  SELECT 
    [Time],
    [Datetime],
    CAST(Bunch_wt_op AS FLOAT) AS Bunch_wt_op,
    LEAD([DateTime]) OVER (ORDER BY [DateTime] ASC) AS NextTime,
    ' + QUOTENAME(@col) + N' AS Conveyor_Speed
  FROM ' + QUOTENAME(@table_name) + N'
  WHERE [DateTime] > @startDate
)
SELECT 
  DATEDIFF(SECOND, CAST(@startDate AS DATETIME), GETDATE()) AS TotalSeconds,
  SUM(CASE 
        WHEN Conveyor_Speed = 0 AND NextTime IS NOT NULL
        THEN DATEDIFF(SECOND, [Datetime], NextTime)
        ELSE 0 
      END) AS DowntimeSeconds,
  DATEDIFF(SECOND, CAST(@startDate AS DATETIME), GETDATE()) -
   SUM(CASE 
        WHEN Conveyor_Speed = 0 AND NextTime IS NOT NULL
        THEN DATEDIFF(SECOND, [DateTime], NextTime)
        ELSE 0 
      END) AS UptimeSeconds
FROM Ordered;
';

EXEC sp_executesql @sql, N'@startDate DATETIME', @startDate=@startDate;
