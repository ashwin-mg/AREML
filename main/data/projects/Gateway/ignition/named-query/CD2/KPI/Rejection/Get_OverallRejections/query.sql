DECLARE @LineList NVARCHAR(MAX) = :linekey;
DECLARE @MachineList NVARCHAR(MAX) = :machinekey;
DECLARE @DefectCode NVARCHAR(MAX) = '';  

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
    RT.DefectCode AS DefectCode,
    SUM(RT.RejectionCount) AS RejectionCount
    
FROM CD2_RejectionTracker RT
LEFT JOIN CD2_Line L ON RT.LineKey = L.LineKey
LEFT JOIN CD2_Machines M ON RT.MachineKey = M.MachineKey 
WHERE
    (@LineList IS NULL OR @LineList = '' OR RT.LineKey IN (SELECT linekey FROM LineKeys))
    AND
    (@MachineList IS NULL OR @MachineList = '' OR RT.MachineKey IN (SELECT MachineKey FROM MachineKeys))
    AND
    (@DefectCode IS NULL OR @DefectCode = '' OR RT.DefectCode = @DefectCode)  
    AND [Date] >= CAST(:starttime AS DATE) 
    AND [Date] < CAST(:endtime AS DATE) 
GROUP BY RT.DefectCode
ORDER BY  SUM(RT.RejectionCount) DESC;

