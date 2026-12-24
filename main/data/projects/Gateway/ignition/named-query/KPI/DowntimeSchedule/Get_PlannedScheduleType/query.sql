select type as 'Type', id from abd2_plannedScheduleType
where SectionKey = :section and (SubSectionKey = :subSection OR (:subSection IS NULL AND SubSectionKey IS NULL))
and enabled = 1