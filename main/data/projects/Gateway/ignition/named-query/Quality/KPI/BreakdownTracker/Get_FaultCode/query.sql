select FaultKey as value, FaultCode as label from FaultCodes
where (SectionKey = :SectionKey and EquipmentKey = :EquipmentKey and DowntimeType = :DowntimeType and (SubSectionKey = :SubSectionKey OR SubSectionKey IS NULL) 
and (SubStation = :SubStation OR Substation is NULL)) 
OR (SectionKey =:SectionKey AND SubSectionKey IS NULL AND EquipmentKey IS NULL AND DowntimeType=:DowntimeType)
OR (SectionKey =:SectionKey AND SubSectionKey = :SubSectionKey AND EquipmentKey IS NULL AND DowntimeType=:DowntimeType)
