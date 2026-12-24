SELECT ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS Serial_No
      ,f.FaultKey as ID
      ,s.SectionName as Section
      ,s.SectionKey as SectionKey
      ,ss.SubSectionName as SubSection
      ,ss.SubSectionKey as SubSectionKey
      ,l.LineName as LineName
      ,l.LineKey as LineKey
      ,e.Equipment as Equipment
      ,e.EquipmentKey as EquipmentKey
      ,f.SubStation as SubStation
      ,f.LossType as LossType
      ,f.FaultCode as Fault_Code
      ,f.DowntimeType as Downtime_Type
      ,f.Description as Description
      ,CONCAT(l.LineName, ' (', l.LineDiscription, ')') as LineNameAndDiscription
  FROM [AREML].[dbo].[FaultCodes] f
  left join Section s on f.SectionKey = s.SectionKey
  left join SubSection ss on f.SubSectionKey = ss.SubSectionKey
  left join Equipments e on f.EquipmentKey = e.EquipmentKey
  left join Line l on f.LineKey = l.LineKey
  where Enabled = 1
	and s.SectionKey = :SectionKey
  	and (
        ss.SubSectionKey = :SubSectionKey
        OR (:SubSectionKey IS NULL AND ss.SubSectionKey IS NULL)
      );