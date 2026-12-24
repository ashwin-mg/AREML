SELECT 
    s.Id as sopId,
    s.StepNumber as stepNumber,
    s.PlantKey as plantID,
    s.LineKey as lineId,
    s.SectionKey as sectionId,
    s.VariantKey as variantId,
    s.FormId as formId,
    d.StepDescription as stepDescription,
    d.StdTime as stdTime,
    s.EntryTimestamp as startTime,
    s.StopTimestamp as stopTime,
    s.Duration as duration
FROM dbo.ChangeOverSOP s
JOIN dbo.SOPDefinition_Master d 
     ON s.formid = d.formid 
    AND s.stepnumber = d.stepNumber
WHERE s.PlantKey  = :PlantId
  AND s.LineKey    = :LineId
  AND s.SectionKey = :SectionId
  AND s.VariantKey = :VariantId
  AND s.sessionId  = :sessionId
  AND s.formUid = :formUid
  AND s.StepNumber <= (
        SELECT MAX(stepNumber) 
        FROM dbo.SOPDefinition_Master 
        WHERE formid = s.formid
    )
  AND NOT EXISTS (
    SELECT 1 FROM dbo.ChangeOverSOP s2
    WHERE s2.formid = s.formid
      AND s2.PlantKey = :PlantId
      AND s2.LineKey = :LineId
      AND s2.SectionKey = :SectionId
      AND s2.VariantKey = :VariantId
      AND s2.sessionId = :sessionId
      AND s2.formUid = :formUid
      AND s2.StepNumber = (
          SELECT MAX(stepNumber) 
          FROM dbo.SOPDefinition_Master 
          WHERE formid = s.formid
      )
      AND s2.StopTimestamp IS NOT NULL
)
ORDER BY d.StepNumber;
