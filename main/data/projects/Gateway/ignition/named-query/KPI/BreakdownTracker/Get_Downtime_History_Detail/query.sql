DECLARE @LineList NVARCHAR(MAX) = :line;
DECLARE @LossType NVARCHAR(100) = :losstype;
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
    CASE
    WHEN d.shift = 'C' 
         AND CAST(d.starttime AS TIME) <= '06:10:00'
    THEN CAST(DATEADD(DAY, -1, d.EndTime) AS DATE)
    ELSE CAST(d.Starttime AS DATE)
    END AS [Date],
    d.shift,
    d.starttime,
    d.endtime,
    (d.downtimeseconds / 60.0) AS Duration,
    l.lineName AS [Line],
    e.Equipment AS Equipment,
    d.Equipment AS ReasonEquipment,
    d.DowntimeType AS DowntimeType,
    COALESCE(f.LossType, 'No Loss Type Updated') AS LossType,
    COALESCE(CAST(f.faultcode AS VARCHAR(50)), 'No Reasons Updated') AS FaultCode,
    COALESCE(NULLIF(d.RootCause, ''), '') AS RootCause,
    COALESCE(NULLIF(d.ImmediateAction, ''), '') AS ImmediateAction,
    d.comments AS Comments
FROM downtimetracker d
LEFT JOIN faultcodes f 
    ON d.faultcode = f.faultkey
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
    AND d.StartTime  >= :startDate AND d.EndTime <=  :endDate

    AND (
        @LossType IS NULL
        OR (
            @LossType = 'No Loss Type Updated'
            AND (f.LossType IS NULL OR f.LossType = '')
        )
        OR (
            @LossType <> 'No Loss Type Updated'
            AND f.LossType = @LossType
        )
    )
    AND (
        @LineList IS NULL 
        OR @LineList = ''
        OR l.linekey IN (SELECT linekey FROM LineKeys)
    )
    AND (
       @EquipmentList IS NULL 
        OR @EquipmentList = ''
        OR e.EquipmentKey IN (SELECT EquipmentKey FROM EquipmentKeys)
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
ORDER BY
    d.entrytimestamp,
    d.starttime;
 