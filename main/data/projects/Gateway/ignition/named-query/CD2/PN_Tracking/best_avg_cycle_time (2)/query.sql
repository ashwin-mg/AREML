DECLARE @MonthStart DATE =
    DATEFROMPARTS(YEAR(GETDATE()), MONTH(GETDATE()), 1);

DECLARE @NextMonthStart DATE =
    DATEADD(MONTH, 1, @MonthStart);

;WITH InputParams AS
(
    SELECT
        LTRIM(RTRIM(CAST(:MachineName AS VARCHAR(50)))) AS MachineName,
        LTRIM(RTRIM(CAST(:MoldName AS VARCHAR(100)))) AS MoldName
)
SELECT
    COALESCE(t.MoldName, i.MoldName) AS MoldName,
    COALESCE(t.MachineName, i.MachineName) AS MachineName,
    t.CYCLETIME AS BestAvgCycleTime,

    COALESCE(
        NULLIF(LTRIM(RTRIM(CAST(t.[operator] AS VARCHAR(100)))), ''),
        NULLIF(LTRIM(RTRIM(r.[Operator Name])), '')
    ) AS OperatorName,

    CASE
        WHEN NULLIF(
            LTRIM(RTRIM(CAST(t.[operator] AS VARCHAR(100)))), ''
        ) IS NOT NULL
            THEN 'CD2_PNTracking'
        WHEN NULLIF(LTRIM(RTRIM(r.[Operator Name])), '') IS NOT NULL
            THEN 'CD2_DailyRoasterManagment'
        ELSE 'Operator Not Available'
    END AS OperatorSource

FROM InputParams i

OUTER APPLY
(
    SELECT TOP (1)
        p.MoldName,
        m.MachineName,
        p.CYCLETIME,
        p.[operator],
        p.STARTTIME
    FROM areml.dbo.CD2_PNTracking p
    INNER JOIN areml.dbo.CD2_Machines m
        ON p.MachineKey = m.MachineKey
    WHERE
        LTRIM(RTRIM(m.MachineName)) = i.MachineName
        AND LTRIM(RTRIM(p.MoldName)) = i.MoldName
        AND p.STARTTIME >= @MonthStart
        AND p.STARTTIME < @NextMonthStart
        AND p.CYCLETIME IS NOT NULL
        AND p.CYCLETIME > 0
    ORDER BY
        p.CYCLETIME ASC,
        p.STARTTIME DESC
) t

OUTER APPLY
(
    SELECT TOP (1)
        dr.[Operator Name]
    FROM areml.dbo.CD2_DailyRoasterManagment dr
    WHERE
        (
            LTRIM(RTRIM(dr.[Machine Number])) = i.MachineName
            OR LTRIM(RTRIM(dr.[Old Machine No])) = i.MachineName
        )
        AND dr.[enable] = 1
        AND dr.ActionDate < DATEADD(
            DAY, 1, CONVERT(DATE, GETDATE())
        )
        AND NULLIF(LTRIM(RTRIM(dr.[Operator Name])), '') IS NOT NULL
    ORDER BY
        dr.ActionDate DESC,
        dr.updatetimestamp DESC,
        dr.ID DESC
) r;
