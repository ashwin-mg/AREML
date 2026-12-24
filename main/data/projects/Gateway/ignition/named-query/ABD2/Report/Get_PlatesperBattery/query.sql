SELECT 
    TOP 1(Negative_plate_per_battery) AS negplateperbattery,
    (Positive_plate_per_battery) AS posplateperbattery
FROM ItemCodeToLine
WHERE item_code IN (
    SELECT TRIM(value)
    FROM STRING_SPLIT(:partNo, ',')
)