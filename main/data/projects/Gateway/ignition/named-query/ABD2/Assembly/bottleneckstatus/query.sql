DECLARE @shiftStart DATETIME = :shiftStart
DECLARE @lineNo VARCHAR(10) = CAST(:lineNo AS VARCHAR)
DECLARE @machine VARCHAR(50) = :machine
DECLARE @tbl NVARCHAR(200)

SET @tbl = 'ABD2_L' + @lineNo + '_' + @machine

DECLARE @sql NVARCHAR(MAX)

-- =====================================================
-- COS MACHINE LOGIC
-- =====================================================
IF UPPER(@machine) = 'COS'
BEGIN

SET @sql =
'
;WITH LASTDATA AS
(
    SELECT TOP 1
           Prod,
           Auto,
           [Datetime] AS LastSignalTime
    FROM ' + QUOTENAME(@tbl) + '
    WHERE [Datetime] >= @shiftStart
    ORDER BY ID DESC
)

SELECT
    LastSignalTime,

    CASE
        WHEN LastSignalTime IS NULL THEN ''NO DATA''

        WHEN Prod = 1 AND Auto = 1
             THEN ''RUNNING''

        ELSE ''DOWN''
    END AS LineStatus

FROM LASTDATA
'

END

-- =====================================================
-- OTHER MACHINES LOGIC
-- =====================================================
ELSE
BEGIN

SET @sql =
'
;WITH LASTDATA AS
(
    SELECT TOP 1
           [Datetime] AS LastSignalTime
    FROM ' + QUOTENAME(@tbl) + '
    WHERE [Datetime] >= @shiftStart
    ORDER BY [Datetime] DESC
)

SELECT
    LastSignalTime,

    CASE
        WHEN LastSignalTime IS NULL THEN ''NO DATA''

        WHEN DATEDIFF(SECOND, LastSignalTime, GETDATE()) >= 120
             THEN ''DOWN''

        ELSE ''RUNNING''
    END AS LineStatus

FROM LASTDATA
'

END

EXEC sp_executesql
    @sql,
    N'@shiftStart DATETIME',
    @shiftStart = @shiftStart;