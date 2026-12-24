select sum(duration) from changeoversop 
where formId = :formId
  AND sessionId = :sessionId
  AND PlantKey  = :PlantId
  AND LineKey    = :LineId
  AND SectionKey = :SectionId
  AND VariantKey = :VariantId
  AND SessionId  = :sessionId