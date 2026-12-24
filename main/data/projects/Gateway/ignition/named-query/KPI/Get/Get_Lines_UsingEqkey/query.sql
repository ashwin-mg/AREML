SELECT 
    LineKey AS value,
    LineName AS label
FROM Line 
WHERE SectionKey = :SectionKey 
  AND (SubSectionKey = :SubSectionKey OR SubSectionKey IS NULL)
  AND (EquipmentKey =  :EquipmentKey OR EquipmentKey IS NULL)
