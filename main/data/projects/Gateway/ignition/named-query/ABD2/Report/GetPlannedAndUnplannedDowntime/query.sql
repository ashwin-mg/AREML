DECLARE @StartTime DATETIME = :StartTime;
DECLARE @EndTime   DATETIME = :EndTime;

WITH DowntimeOverlap AS
(
    SELECT
        L.LineKey,
        L.LineName,
        DT.DowntimeType,

        DATEDIFF(
            SECOND,
            CASE
                WHEN DT.StartTime > @StartTime
                THEN DT.StartTime
                ELSE @StartTime
            END,
            CASE
                WHEN DT.EndTime < @EndTime
                THEN DT.EndTime
                ELSE @EndTime
            END
        ) / 60.0 AS OverlapMinutes

    FROM DowntimeTracker DT
    INNER JOIN Line L
        ON DT.LineKey = L.LineKey

    WHERE
        L.LineID LIKE '%[_]COS'
        AND DT.StartTime < @EndTime
        AND DT.EndTime > @StartTime
        AND DT.LineKey = :lineKey
)

SELECT
    LineKey,
    LineName,

    CAST(
    COALESCE(SUM(
        CASE
            WHEN DowntimeType = 'Planned'
            THEN OverlapMinutes
            ELSE 0
        END
    ), 0)
    AS DECIMAL(18,2)
) AS Planned_Downtime,

CAST(
    COALESCE(SUM(
        CASE
            WHEN DowntimeType = 'Unplanned'
            THEN OverlapMinutes
            ELSE 0
        END
    ), 0)
    AS DECIMAL(18,2)
) AS Unplanned_Downtime,

CAST(
    COALESCE(SUM(
        CASE
            WHEN DowntimeType IS NOT NULL
            THEN OverlapMinutes
            ELSE 0
        END
    ), 0)
    AS DECIMAL(18,2)
) AS Total_Downtime

FROM DowntimeOverlap
GROUP BY
    LineKey,
    LineName
ORDER BY
    LineName;