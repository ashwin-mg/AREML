select distinct(LossType) as value, LossType as label
from FaultCodes
where (SectionKey = :SectionKey and DowntimeType = :DowntimeType and (SubSectionKey = :SubSectionKey OR SubSectionKey IS NULL)) 
OR (SectionKey =:SectionKey AND SubSectionKey IS NULL  AND DowntimeType=:DowntimeType)
OR (SectionKey =:SectionKey AND SubSectionKey = :SubSectionKey AND DowntimeType=:DowntimeType);