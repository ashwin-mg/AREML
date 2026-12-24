SELECT DISTINCT
    EquipmentKey AS value,
    Equipment AS label
FROM Equipments
WHERE SectionKey = TRY_CONVERT(INT, :sectionKey)
  AND (
        NULLIF(LTRIM(RTRIM(:subSectionKey)), '') IS NULL
        OR SubSectionKey = TRY_CONVERT(
            INT,
            NULLIF(LTRIM(RTRIM(:subSectionKey)), '')
        )
      )
  AND LOWER(Equipment) <> LOWER('Strip Casting');