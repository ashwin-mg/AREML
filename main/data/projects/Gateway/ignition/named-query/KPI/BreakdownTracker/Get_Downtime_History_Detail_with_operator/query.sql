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
),

-- ✅ Get latest schedule per shift
LatestSchedule AS (
    SELECT *,
           ROW_NUMBER() OVER (
               PARTITION BY schedule_id 
               ORDER BY entry_timestamp DESC
           ) AS rn
    FROM shiftMonthSchedule
)

SELECT 
    CAST(d.entrytimestamp AS DATE) AS [Date],

    -- ✅ Derived Shift (6 AM logic)
    CASE 
        WHEN CAST(x.ShiftedTime AS TIME) < '08:00:00' THEN 'MS'
        WHEN CAST(x.ShiftedTime AS TIME) < '16:00:00' THEN 'AS'
        ELSE 'NS'
    END AS shift,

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

    -- ✅ Latest operator
    Z.emp_name AS Supervisor,

    d.comments AS Comments

FROM downtimetracker d

-- ✅ Normalize time + production logic
CROSS APPLY (
    SELECT DATEADD(HOUR, -6, d.starttime) AS ShiftedTime
) x

LEFT JOIN faultcodes f 
    ON d.faultcode = f.faultkey

LEFT JOIN line l 
    ON d.linekey = l.linekey

LEFT JOIN Equipments e 
    ON d.EquipmentKey = e.EquipmentKey 

-- ✅ Join latest schedule
LEFT JOIN LatestSchedule Z
    ON Z.schedule_id = 
        CASE 
            WHEN CAST(x.ShiftedTime AS TIME) < '08:00:00' THEN 1  -- MS
            WHEN CAST(x.ShiftedTime AS TIME) < '16:00:00' THEN 2  -- AS (includes G2)
            ELSE 3                                                -- NS
        END
    AND Z.rn = 1

WHERE
    d.entrytimestamp BETWEEN :startDate AND :endDate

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