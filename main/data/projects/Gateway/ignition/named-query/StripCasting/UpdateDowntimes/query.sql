UPDATE DowntimeTracker
SET
    EndTime = :EndTime
WHERE
    EndTime IS NULL
    AND LineKey = :LineKey
    AND EquipmentKey = :EquipmentKey
    AND SectionKey = :SectionKey
    AND SubSectionKey = :SubSectionKey;