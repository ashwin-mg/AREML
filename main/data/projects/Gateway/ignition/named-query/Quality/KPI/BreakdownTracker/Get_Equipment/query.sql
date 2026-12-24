select EquipmentKey as value, Equipment as label from Equipments
where SectionKey = :SectionKey and (SubSectionKey = :SubSectionKey OR SubSectionKey IS NULL)
