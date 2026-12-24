SELECT  f.FaultKey as ID
      ,s.SectionName as Section
      ,s.SectionKey as SectionKey
      ,ss.SubSectionName as SubSection
      ,ss.SubSectionKey as SubSectionKey
      ,e.Equipment as Equipment
      ,e.EquipmentKey as EquipmentKey
      ,f.SubStation as SubStation
      ,f.FaultCode as Fault_Code
      ,f.DowntimeType as Downtime_Type
      ,f.Description as Description
  FROM [AREML].[dbo].[FaultCodes] f
  left join Section s on f.SectionKey = s.SectionKey
  left join SubSection ss on f.SubSectionKey = ss.SubSectionKey
left join Equipments e on f.EquipmentKey = e.EquipmentKey;