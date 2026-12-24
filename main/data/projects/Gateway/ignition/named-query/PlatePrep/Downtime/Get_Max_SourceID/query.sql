SELECT COALESCE(MAX(SourceID), 0) AS MaxSourceID
FROM DowntimeTracker
WHERE LineKey = :linekey
  AND EquipmentKey = equipmentkey;