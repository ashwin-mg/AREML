SELECT 
    d.Line,
    d.Type,
    d.B,
    d.C,
    d.A,
    d.ActionDate,
    e.Equipment
FROM downtimeschedule d
LEFT JOIN equipments e 
    ON d.EquipmentKey = e.EquipmentKey 
WHERE d.enable = 1
  AND (
    :date IS NULL
    OR :date = ''
    OR CAST(d.ActionDate AS DATE) = CAST(:date AS DATE)
  )
  AND d.SectionKey = :SectionKey
  AND (
    d.SubSectionKey = :SubSectionKey
    OR (:SubSectionKey IS NULL AND d.SubSectionKey IS NULL)
  )
  AND (
    (:SectionKey = 1 AND :SubSectionKey = 1 AND d.EquipmentKey IS NOT NULL)
    OR 
    (NOT (:SectionKey = 1 AND :SubSectionKey = 1) AND d.EquipmentKey IS NULL)
  )
ORDER BY d.ActionDate DESC, d.Line ASC, e.Equipment ASC;