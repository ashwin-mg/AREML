SELECT Line,Type,  B, C,A, ActionDate
FROM downtimeschedule d
left join Section s on d.SectionKey = s.SectionKey
left join SubSection ss on d.SubSectionKey = ss.SubSectionKey
WHERE enable = 1
  AND (
    :date IS NULL
    OR :date = ''
    OR CAST(ActionDate AS DATE) = :date)
	and s.SectionKey = :SectionKey
	and (
    ss.SubSectionKey = :SubSectionKey
    OR (:SubSectionKey IS NULL AND ss.SubSectionKey IS NULL)
	)
	order by actionDate Desc, line asc
