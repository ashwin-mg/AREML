select distinct(LossType) from faultcodes where SectionKey =  :sectionKey  
and (SubSectionKey = :subSectionKey OR SubSectionKey IS NULL) 
and (
      (:sectionKey = 1 AND (LineKey = :lineKey OR LineKey IS NULL))
      OR
      (:sectionKey = 2 AND LineKey IS NULL)
    )
and DowntimeType =:DowntimeType and enabled = 1
 