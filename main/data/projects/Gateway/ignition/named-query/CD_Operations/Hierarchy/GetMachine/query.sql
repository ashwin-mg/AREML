DECLARE @LineList NVARCHAR(MAX) = :linekey;

WITH LineKeys AS (
    SELECT TRY_CAST(value AS INT) AS LineKey
    FROM STRING_SPLIT(@LineList, ',')
    WHERE TRY_CAST(value AS INT) IS NOT NULL
)
SELECT
    m.MachineKey AS value,
    m.MachineName AS label
FROM dbo.Machines m
WHERE m.PlantKey = :plant_id
  AND m.LineKey IN (SELECT LineKey FROM LineKeys);
