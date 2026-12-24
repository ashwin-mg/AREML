SELECT LineKey
from Line
where LineName = :LineName and SectionKey = :SectionKey
  	and (
        SubSectionKey = :SubSectionKey
        OR (:SubSectionKey IS NULL AND SubSectionKey IS NULL)
      );