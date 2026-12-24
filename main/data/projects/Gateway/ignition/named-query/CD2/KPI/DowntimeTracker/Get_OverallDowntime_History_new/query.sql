DECLARE @LineList NVARCHAR(MAX) = :line;
DECLARE @MachineList NVARCHAR(MAX) = :machine;

WITH LineKeys AS (
    SELECT TRY_CAST(value AS INT) AS LineKey
    FROM STRING_SPLIT(@LineList, ',')
    WHERE TRY_CAST(value AS INT) IS NOT NULL
),
MachineKeys AS (
    SELECT TRY_CAST(value AS INT) AS MachineKey
    FROM STRING_SPLIT(@MachineList, ',')
    WHERE TRY_CAST(value AS INT) IS NOT NULL
)

SELECT
    SUM(a.DowntimeSeconds / 60.0) AS TotalDowntimeMinutes,
    a.LossType,
    a.LossKey AS [Key]
FROM (
    SELECT 
        CASE
            WHEN d.LossType IS NULL OR d.LossType = '' 
                THEN 'No Reasons Updated'
            ELSE d.LossType
        END AS LossType,

        d.LossType AS LossKey,

        d.DowntimeSeconds
    FROM 
        [dbo].[CD2_DowntimeTracker] d
    LEFT JOIN 
        [dbo].[CD2_Line] l ON d.LineKey = l.LineKey
    LEFT JOIN 
        [dbo].[CD2_Machines] M ON M.MachineKey = d.MachineKey
    WHERE 
        d.EntryTimestamp BETWEEN :startDate AND :endDate

        AND (
            @LineList IS NULL OR @LineList = ''
            OR l.LineKey IN (SELECT LineKey FROM LineKeys)
        )
        AND (
            @MachineList IS NULL OR @MachineList = ''
            OR M.MachineKey IN (SELECT MachineKey FROM MachineKeys)
        )

        AND d.DowntimeSeconds IS NOT NULL
        AND d.DowntimeSeconds > 300
        -- Logger conditions added:
        --AND d.FaultKey IS NULL
        AND (
            d.Parent IS NOT NULL
            OR NOT EXISTS (
                SELECT 1
                FROM [dbo].[CD2_DowntimeTracker] c
                WHERE c.Parent = d.DowntimeID
            )
        )
) a
GROUP BY 
    a.LossType,
    a.LossKey
ORDER BY 
    TotalDowntimeMinutes DESC;