SELECT
    item_code,
    ISNULL(Mold_ID,'No Record') AS Mold_ID,
    NULLIF(LTRIM(RTRIM(Sector)), '') AS Sector
FROM ItemCodeToLine
WHERE item_code IN ({partNumbers});