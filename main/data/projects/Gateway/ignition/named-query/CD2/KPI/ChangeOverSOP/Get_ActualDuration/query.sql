select sum(duration) from CD2_ChangeoverSOP
where formId = :formId
  AND SessionId = :sessionId
  AND PlantKey  = :PlantId
  AND LineKey    = :LineId
  AND SectionKey = :SectionId
  AND MoldName = :MoldName