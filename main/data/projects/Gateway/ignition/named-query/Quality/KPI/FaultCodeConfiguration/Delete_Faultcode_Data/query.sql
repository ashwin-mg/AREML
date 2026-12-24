delete from FaultCodes
where SectionKey = :Section 
	and (SubSectionKey =:Subsec or SubSectionKey is NUll)
	and (EquipmentKey = :Equipment or EquipmentKey is Null) 
	and FaultCode = :FaultCode 
	and DowntimeType = :DtType