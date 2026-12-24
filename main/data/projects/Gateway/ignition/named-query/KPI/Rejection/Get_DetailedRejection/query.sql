DECLARE @LineList NVARCHAR(MAX) = :linekey;

WITH LineKeys AS (
    SELECT TRY_CAST(value AS INT) AS linekey
    FROM STRING_SPLIT(@LineList, ',')
    WHERE TRY_CAST(value AS INT) IS NOT NULL
)

SELECT 
    CAST(RT.EntryTimestamp AS DATETIME) AS [DATETIME],
    L.LineName AS Line,
    RT.Shift AS Shift,
    RT.Batery_PartNumber AS PartNumber,
	CASE
	    WHEN :section = 1 AND TRY_CONVERT(INT, :subsection) = 1
	        THEN E.Equipment
	    ELSE RT.Station
	END AS StationOrMachine,
    RT.RejectType AS RejectionType,
    RT.Faultcode AS Faultcode,
    RT.RejectionCount AS RejectionCount,
    COALESCE(RT.Status, '') AS Status,
    COALESCE(RT.Battery_Serial_No, '') AS BatterySerialNumber,
    RT.Comments AS Comments

FROM [AREML].[dbo].[RejectionTracker] RT

LEFT JOIN [AREML].[dbo].[Line] L
    ON RT.LineKey = L.LineKey
    
LEFT JOIN [AREML].[dbo].[Equipments] E
    ON RT.MachineKey = E.EquipmentKey
WHERE
    RT.SectionKey = TRY_CONVERT(INT, :section)

    AND (
        CAST(RT.[Date] AS DATE) = TRY_CONVERT(DATE, :datetime)
        OR (
            (:datetime = '' OR :datetime IS NULL)
            AND CAST(RT.[Date] AS DATE)
                BETWEEN CAST(:fromDate AS DATE)
                AND CAST(:toDate AS DATE)
        )
    )

    AND (
        RT.Shift = :Shift
        OR (:Shift = '' OR :Shift IS NULL)
    )

    AND (
        @LineList IS NULL
        OR @LineList = ''
        OR RT.LineKey IN (
            SELECT linekey
            FROM LineKeys
        )
    )

    AND (
    	 RT.SectionKey = 2
        OR NULLIF(LTRIM(RTRIM(:subsection)), '') IS NULL
        OR RT.SubSectionKey = TRY_CONVERT(
            INT,
            NULLIF(LTRIM(RTRIM(:subsection)), '')
        )
    );
 