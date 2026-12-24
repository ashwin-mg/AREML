SELECT
    -1 AS value,
    'All Lines' AS label
UNION ALL
SELECT
    LineKey AS value,
    LTRIM(RTRIM(LineName)) AS label
FROM dbo.Line
WHERE PlantKey = :PlantKey;
