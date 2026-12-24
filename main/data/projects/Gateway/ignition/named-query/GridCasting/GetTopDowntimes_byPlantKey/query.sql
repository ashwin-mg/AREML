WITH DowntimeData AS (
    SELECT
        COALESCE(
		    NULLIF(LTRIM(RTRIM(fc.FaultCode)), ''),
		    'No reason updated'
		) AS header,
        dt.DowntimeSeconds,
        e.Equipment AS MachineName
    FROM dbo.DowntimeTracker dt
    Left JOIN dbo.FaultCodes fc
        ON dt.FaultCode = fc.FaultKey
    INNER JOIN dbo.Equipments e
        ON dt.EquipmentKey = e.EquipmentKey
    WHERE dt.PlantKey = :PlantKey
      AND dt.SectionKey = :SectionKey
      AND dt.SubSectionKey = TRY_CONVERT(INT, :SubSectionKey)
      AND dt.Shift = :shift
      AND e.Equipment LIKE 'GC-%'
      AND dt.DowntimeSeconds > 120
),
TopDowntimes AS (
    SELECT TOP 5
        header,
        SUM(CAST(DowntimeSeconds AS BIGINT)) AS TotalSeconds,
        CAST(
            ROUND(SUM(CAST(DowntimeSeconds AS BIGINT)) / 60.0, 0)
            AS INT
        ) AS minutes,
        ROW_NUMBER() OVER (
            ORDER BY SUM(CAST(DowntimeSeconds AS BIGINT)) DESC,
                     header
        ) AS rank
    FROM DowntimeData
    GROUP BY header
    ORDER BY rank
),
DistinctMachines AS (
    SELECT DISTINCT
        header,
        MachineName
    FROM DowntimeData
)
SELECT
    td.header,
    td.minutes,
    td.rank,
    STRING_AGG(dm.MachineName, ',')
        WITHIN GROUP (ORDER BY dm.MachineName) AS MachineNames
FROM TopDowntimes td
INNER JOIN DistinctMachines dm
    ON td.header = dm.header
GROUP BY
    td.header,
    td.minutes,
    td.rank
ORDER BY td.rank;