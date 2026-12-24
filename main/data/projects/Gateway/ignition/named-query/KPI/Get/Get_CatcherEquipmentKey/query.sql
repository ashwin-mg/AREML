SELECT [EquipmentKey]
      ,[SectionKey]
      ,[SubSectionKey]
      ,[Equipment]
      ,[Description]
      ,[EquipmentCode]
  FROM [Equipments]
  WHERE Equipment = :equipment
  AND SectionKey = :section
  AND SubSectionKey = :subSection