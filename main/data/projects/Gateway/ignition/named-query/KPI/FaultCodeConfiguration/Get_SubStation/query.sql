select distinct isnull(f.SubStation,'null') as value, isnull(f.SubStation,'null') as label
from FaultCodes f
left join Section s on f.SectionKey = s.SectionKey
left join Equipments e on f.EquipmentKey = e.EquipmentKey
where s.SectionKey = :Section and e.Equipmentkey = :Equipment  and f.substation != 'NULL' and f.substation != ''
