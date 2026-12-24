select distinct(FaultCode) as value, FaultCode as label
from FaultCodes
where (SectionKey = :SectionKey and EquipmentKey = :EquipmentKey and DowntimeType = :DowntimeType and (SubSectionKey = :SubSectionKey OR SubSectionKey IS NULL)
and Substation =:SubStation OR :SubStation is Null) 
OR (SectionKey =:SectionKey AND SubSectionKey IS NULL AND EquipmentKey IS NULL AND DowntimeType=:DowntimeType)
OR (SectionKey =:SectionKey AND SubSectionKey = :SubSectionKey AND EquipmentKey IS NULL AND DowntimeType=:DowntimeType)
AND LossType = :LossType;