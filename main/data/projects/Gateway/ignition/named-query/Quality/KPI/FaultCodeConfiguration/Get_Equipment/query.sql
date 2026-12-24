select Equipment As label, EquipmentKey as value
from Equipments
where SectionKey = :SectionKey and (SubSectionKey = :SubSectionKey OR SubSectionKey IS NULL)