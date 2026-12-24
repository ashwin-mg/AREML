DECLARE @LineList NVARCHAR(MAX) = :linekey;
DECLARE @MachineList NVARCHAR(MAX) = :machinekey;
DECLARE @Shift NVARCHAR(50) = :Shift;

WITH LineKeys AS (
    SELECT TRY_CAST(value AS INT) AS linekey
    FROM STRING_SPLIT(@LineList, ',')
    WHERE TRY_CAST(value AS INT) IS NOT NULL
),
MachineKeys AS (
    SELECT TRY_CAST(value AS INT) AS MachineKey
    FROM STRING_SPLIT(@MachineList, ',')
    WHERE TRY_CAST(value AS INT) IS NOT NULL
)

SELECT  
    RT.EntryTimestamp AS DateTime,
    L.lineName AS LineName,
    M.MachineName AS MachineName,
    RT.Shift AS Shift,
    RT.Recipe AS Recipe, 
    RT.ItemCode AS ItemCode,
    RT.RejectionType AS RejectionType,
    RT.Process AS Process,
    RT.DefectCode AS DefectCode,
    RT.RejectionCount AS RejectionCount,
    RT.Comments AS Comments

FROM CD2_RejectionTracker RT

LEFT JOIN CD2_Line L 
    ON RT.LineKey = L.LineKey

LEFT JOIN CD2_Machines M 
    ON RT.MachineKey = M.MachineKey 

WHERE
    (
        @LineList IS NULL 
        OR @LineList = '' 
        OR RT.LineKey IN (SELECT linekey FROM LineKeys)
    )
    AND
    (
        @MachineList IS NULL 
        OR @MachineList = '' 
        OR RT.MachineKey IN (SELECT MachineKey FROM MachineKeys)
    )
    AND
    (
        :Date IS NULL
        OR :Date = ''
        OR RT.[Date] = :Date
    )
    AND
    (
        :Shift IS NULL
        OR :Shift = ''
        OR RT.[Shift] = :Shift
    )
    AND RT.[Date] >= CAST(:starttime AS DATE)
    AND RT.[Date] <= CAST(:endtime AS DATE)

ORDER BY RT.[Date] DESC;