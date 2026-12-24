DECLARE @LineList NVARCHAR(MAX) = :line;
DECLARE @EquipmentList NVARCHAR(MAX) = :equipment;

WITH LineKeys AS (
    SELECT TRY_CAST(value AS INT) AS linekey
    FROM STRING_SPLIT(@LineList, ',')
    WHERE TRY_CAST(value AS INT) IS NOT NULL
),
EquipmentKeys AS (
    SELECT TRY_CAST(value AS INT) AS Equipmentkey
    FROM STRING_SPLIT(@EquipmentList, ',')
    WHERE TRY_CAST(value AS INT) IS NOT NULL
)

SELECT
    COALESCE(f.LossType, 'No Loss Type Updated') AS LossType,
    SUM(d.downtimeseconds / 60.0) AS TotalDowntimeMinutes
FROM downtimetracker d
LEFT JOIN FaultCodes f 
    ON d.faultcode = f.faultKey
LEFT JOIN line l 
    ON d.linekey = l.linekey
LEFT JOIN Equipments e 
    ON d.EquipmentKey = e.EquipmentKey  

WHERE
	d.SectionKey = :SectionKey
  	and (
        d.SubSectionKey = :SubSectionKey
        OR (:SubSectionKey IS NULL AND d.SubSectionKey IS NULL)
      )
    -- ✅ Changed ONLY this line
    AND d.StartTime >= :startDate 
    AND d.EndTime <= :endDate

    AND (
        @LineList IS NULL 
        OR @LineList = '' 
        OR l.linekey IN (SELECT linekey FROM LineKeys)
    )
    AND (
        @EquipmentList IS NULL 
        OR @EquipmentList = '' 
        OR e.EquipmentKey IN (SELECT Equipmentkey FROM EquipmentKeys)
    )
    AND d.downtimeseconds >= 120
    AND (
        d.Parent IS NOT NULL
        OR NOT EXISTS (
            SELECT 1
            FROM DowntimeTracker c
            WHERE c.Parent = d.DowntimeID
        )
    )
GROUP BY
    COALESCE(f.LossType, 'No Loss Type Updated')
ORDER BY
    LossType;