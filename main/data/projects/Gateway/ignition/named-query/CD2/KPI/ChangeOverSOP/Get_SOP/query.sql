 SELECT 
    s.Id as sopId,
    s.StepNumber as stepNumber,
    s.PlantKey as plantID,
    s.LineKey as lineId,
    s.MachineKey as MachineId,
    s.MoldName as MoldName,
    s.FormId as formId,
    d.StepDescription as stepDescription,
    d.StdTime as stdTime,
    s.EntryTimestamp as startTime,
    s.StopTimestamp as stopTime,
    s.Duration as duration,
    s.Itemcode as itemcode
FROM dbo.CD2_ChangeOverSOP s
JOIN dbo.CD2_SOPDefinition_Master d 
     ON s.formid = d.formid 
    AND s.stepnumber = d.stepNumber
WHERE s.PlantKey  = :PlantId
  AND s.LineKey    = :LineId
  AND s.MachineKey  = :MachineId
  AND s.MoldName = :MoldName
  AND s.sessionId  = :sessionId
  AND s.formUid = :formUid
  AND s.FormId = :FormId 
  AND s.StepNumber <= (
        SELECT MAX(stepNumber) 
        FROM dbo.CD2_SOPDefinition_Master 
        WHERE formid = s.formid
    )
  AND NOT EXISTS (
    SELECT 1 FROM dbo.CD2_ChangeOverSOP s2
    WHERE s2.formid = s.formid
      AND s2.PlantKey = :PlantId
      AND s2.LineKey = :LineId
      AND s2.MoldName = :MoldName
      AND s2.sessionId = :sessionId
      AND s2.formUid = :formUid
      AND s2.StepNumber = (
          SELECT MAX(stepNumber) 
          FROM dbo.CD2_SOPDefinition_Master 
          WHERE formid = s.formid
      )
      AND s2.StopTimestamp IS NOT NULL
)
ORDER BY d.StepNumber;
