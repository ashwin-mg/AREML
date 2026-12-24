SELECT DISTINCT e.Equipment
FROM FaultCodes f
JOIN Equipments e
    ON e.EquipmentKey = f.EquipmentKey
WHERE f.SectionKey = :SectionKey
  AND (
        (:SubSectionKey IS NULL AND f.SubSectionKey IS NULL)
        OR
        (:SubSectionKey = '' AND f.SubSectionKey IS NULL)
        OR
        (:SubSectionKey <> '' AND f.SubSectionKey = :SubSectionKey)
      )     
  AND f.LossType = :LossType
  AND f.DowntimeType = :DowntimeType
  AND f.Enabled = 1;