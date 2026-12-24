SELECT
    f.FaultKey AS value,
    f.FaultCode AS label
FROM FaultCodes f
INNER JOIN Equipments e
    ON e.EquipmentKey = f.EquipmentKey
WHERE LOWER(f.DowntimeType) = LOWER(:DowntimeType)
  AND f.LossType = :LossType
  AND e.Equipment = :Equipment
  AND f.SectionKey = :sectionKey
  AND (f.SubSectionKey = :subSectionKey OR f.SubSectionKey IS NULL)
  AND (f.LineKey = :lineKey OR f.LineKey IS NULL)
  AND f.Enabled = 1;