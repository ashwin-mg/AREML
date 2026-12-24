DECLARE @col SYSNAME;
DECLARE @timecolumn SYSNAME;

-- Dynamically choose column
IF COL_LENGTH('{table_name}','Act_Cyc_Time') IS NOT NULL
BEGIN
    SET @col = 'Act_Cyc_Time';
    SET @timecolumn = 'Time_Stamp';
END
ELSE IF COL_LENGTH('{table_name}', 'M' + CAST({table_number} AS VARCHAR(10)) + '_Cycle_Interval') IS NOT NULL
BEGIN
    SET @col = 'M' + CAST({table_number} AS VARCHAR(10)) + '_Cycle_Interval';
    SET @timecolumn = '_timestamp';
END
ELSE
BEGIN
    SET @col = 'Act_CT_Avg';
    SET @timecolumn = 'Time_Stamp';
END;

DECLARE @sql NVARCHAR(MAX) = N'
SELECT 
    ISNULL(ROUND(AVG(CAST(' + QUOTENAME(@col) + ' AS FLOAT)), 2) / @divisionFactor, 0) AS avg_cycletime,

    ISNULL(MAX(CAST(' + QUOTENAME(@col) + ' AS FLOAT)), 0) AS Max_CycleTime,

    ISNULL(MIN(CAST(' + QUOTENAME(@col) + ' AS FLOAT)), 0) AS Min_CycleTime,

    ISNULL(STDEVP(CAST(' + QUOTENAME(@col) + ' AS FLOAT)), 0) AS Standard_Deviation,

    ISNULL(ROUND(SUM(CAST(' + QUOTENAME(@col) + ' AS FLOAT)), 2) / @divisionFactor, 0) AS uptime,

    ISNULL(
        (@standard_cycletime) /
        NULLIF((AVG(CAST(' + QUOTENAME(@col) + ' AS FLOAT)) / @divisionFactor), 0),
        0
    ) AS performance,

    DATEDIFF(SECOND, @startdatetime, @enddatetime) AS time_difference,

    ISNULL(
        (SUM(CAST(' + QUOTENAME(@col) + ' AS FLOAT)) / @divisionFactor) /
        NULLIF(DATEDIFF(SECOND, @startdatetime, @enddatetime), 0),
        0
    ) AS uptime_per,

    ISNULL(
        (SUM(CAST(' + QUOTENAME(@col) + ' AS FLOAT)) / @divisionFactor) /
        NULLIF(DATEDIFF(SECOND, @startdatetime, @enddatetime), 0)
        + @planned_downtime,
        0
    ) AS availability,

    ISNULL(
        ROUND(
            DATEDIFF(SECOND, @startdatetime, @enddatetime) -
            (SUM(CAST(' + QUOTENAME(@col) + ' AS FLOAT)) / @divisionFactor),
            2
        ),
        0
    ) AS total_downtime,

    ISNULL(
        (COUNT(CAST(' + QUOTENAME(@col) + ' AS FLOAT))) * @cavity,
        0
    ) AS production,

    ISNULL(
        COUNT(CAST(' + QUOTENAME(@col) + ' AS FLOAT)),
        0
    ) AS cycle_count,

    ISNULL(
        (
            (@standard_cycletime /
            NULLIF((AVG(CAST(' + QUOTENAME(@col) + ' AS FLOAT)) / @divisionFactor), 0))
            *
            ((@quality) /
            NULLIF(DATEDIFF(SECOND, @startdatetime, GETDATE()), 0))
            * @quality
        ),
        0
    ) AS OEE,

    ISNULL(@quality, 0) AS quality,

    ISNULL(
        (DATEDIFF(SECOND, @startdatetime, @enddatetime) /
        NULLIF(@standard_cycletime, 0)) * @cavity,
        0
    ) AS trg_production

FROM ' + QUOTENAME('{table_name}') + '

WHERE ' + QUOTENAME(@timecolumn) + ' > @startdatetime 
AND ' + QUOTENAME(@timecolumn) + ' <= @enddatetime 
AND CAST(' + QUOTENAME(@col) + ' AS FLOAT) != 0
';

EXEC sp_executesql @sql,
    N'@startdatetime DATETIME,@enddatetime DATETIME, @standard_cycletime FLOAT, @planned_downtime FLOAT, @cavity INT, @quality FLOAT, @divisionFactor FLOAT',
    @startdatetime = :startdatetime,
    @enddatetime = :enddatetime,
    @standard_cycletime = :standard_cycletime,
    @planned_downtime = :planned_downtime,
    @cavity = :cavity,
    @divisionFactor = :divisionFactor,
    @quality = :quality;