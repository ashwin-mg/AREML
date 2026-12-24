SELECT
    ROW_NUMBER() OVER (ORDER BY EquipmentKey) AS SrNo,
    EquipmentKey,
    ISNULL(EquipmentCode, '') AS EquipmentCode,
    Equipment,
    SectionKey,
    SubSectionKey
FROM Equipments
WHERE SectionKey = :section