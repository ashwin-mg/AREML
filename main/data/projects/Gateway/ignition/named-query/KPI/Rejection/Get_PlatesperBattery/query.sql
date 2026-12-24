SELECT TOP 1
    ISNULL(Negative_plate_per_battery, 0) AS negplateperbattery,
    ISNULL(Positive_plate_per_battery, 0) AS posplateperbattery
FROM ItemCodeToLine
WHERE item_code IN (
    SELECT TRIM(value)
    FROM STRING_SPLIT(:partNo, ',')
)
ORDER BY item_code;