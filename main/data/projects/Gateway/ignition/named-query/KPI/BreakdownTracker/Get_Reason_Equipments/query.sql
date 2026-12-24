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
  AND (
        (:SectionKey = 1 AND (f.LineKey = :LineKey OR f.LineKey IS NULL))
        OR
        (:SectionKey = 2 AND f.LineKey IS NULL)
      )
  AND f.LossType = :LossType
  AND f.DowntimeType = :DowntimeType
  AND f.Enabled = 1;