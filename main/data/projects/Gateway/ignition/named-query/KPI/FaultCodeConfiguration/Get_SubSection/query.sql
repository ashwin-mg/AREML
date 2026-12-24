Select distinct ss.SubSectionName as label, ss.SubSectionKey as value
from SubSection ss
left join Section s on ss.SectionKey = s.SectionKey
where s.SectionKey = :Section