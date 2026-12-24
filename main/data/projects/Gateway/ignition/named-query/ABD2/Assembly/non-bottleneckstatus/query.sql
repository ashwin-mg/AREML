DECLARE @shiftStart DATETIME = :shiftStart;
DECLARE @lineNo VARCHAR(10) = :lineNo;
DECLARE @bnMachine VARCHAR(20) = :bottleNeckMachine;
DECLARE @thresholdSeconds INT = 900;

DECLARE @sql NVARCHAR(MAX) = '';
DECLARE @machines TABLE(name VARCHAR(20));

INSERT INTO @machines(name)
SELECT name
FROM (VALUES ('PB'),('BMS'),('ICW'),('HS'),('COS')) M(name)
WHERE name <> @bnMachine;

----------------------------------------------------
-- SAFETY
----------------------------------------------------
IF NOT EXISTS (SELECT 1 FROM @machines)
BEGIN
    SELECT 
        'NO DATA' AS LineStatus,
        NULL AS ResponsibleMachine,
        NULL AS LastSignalTime;
    RETURN;
END

----------------------------------------------------
-- BUILD QUERY
----------------------------------------------------
SELECT @sql = @sql +

CASE

----------------------------------------------------
-- COS LOGIC
----------------------------------------------------
WHEN name = 'COS'
THEN '

SELECT
    ''COS'' AS Machine,
    L.LastSignalTime,

    CASE
        WHEN L.Prod = 1 AND L.Auto = 1
             THEN 0
        ELSE ' + CAST(@thresholdSeconds AS VARCHAR) + '
    END AS AgeSeconds

FROM (
    SELECT TOP 1
           Prod,
           Auto,
           [Datetime] AS LastSignalTime
    FROM ' + QUOTENAME('ABD2_L' + @lineNo + '_COS') + '
    WHERE [Datetime] >= @shiftStart
    ORDER BY ID DESC
) L

UNION ALL
'

----------------------------------------------------
-- OTHER MACHINES
----------------------------------------------------
ELSE '

SELECT
    ''' + name + ''' AS Machine,
    L.LastSignalTime,
    DATEDIFF(SECOND, L.LastSignalTime, GETDATE()) AS AgeSeconds

FROM (
    SELECT TOP 1
           [Datetime] AS LastSignalTime
    FROM ' + QUOTENAME('ABD2_L' + @lineNo + '_' + name) + '
    WHERE [Datetime] >= @shiftStart
    ORDER BY [Datetime] DESC
) L

UNION ALL
'

END

FROM @machines;

----------------------------------------------------
-- REMOVE LAST UNION
----------------------------------------------------
IF LEN(@sql) > 10
    SET @sql = LEFT(@sql, LEN(@sql)-10);
ELSE
BEGIN
    SELECT 
        'NO DATA' AS LineStatus,
        NULL AS ResponsibleMachine,
        NULL AS LastSignalTime;
    RETURN;
END

----------------------------------------------------
-- FINAL RESULT
----------------------------------------------------
SET @sql = '

WITH MachineState AS (
' + @sql + '
)

SELECT TOP 1

    CASE
        WHEN LastSignalTime IS NULL THEN ''NO DATA''

        WHEN AgeSeconds >= ' + CAST(@thresholdSeconds AS VARCHAR) + '
             THEN ''DOWN''

        ELSE ''RUNNING''
    END AS LineStatus,

    CASE
        WHEN LastSignalTime IS NULL THEN NULL

        WHEN AgeSeconds >= ' + CAST(@thresholdSeconds AS VARCHAR) + '
             THEN Machine

        ELSE NULL
    END AS ResponsibleMachine,

    LastSignalTime

FROM MachineState
ORDER BY AgeSeconds DESC
';

EXEC sp_executesql
    @sql,
    N'@shiftStart DATETIME',
    @shiftStart = @shiftStart;