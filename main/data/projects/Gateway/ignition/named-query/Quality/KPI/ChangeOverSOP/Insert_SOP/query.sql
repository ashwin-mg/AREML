INSERT INTO dbo.ChangeOverSOP
    (StepKey, PlantKey, LineKey, VariantKey, SectionKey, FormId, StepNumber,EntryTimestamp, InsertedBy, sessionId, formUid)
VALUES
    (:StepKey,:PlantId,:LineId,:VariantId ,:SectionId, :FormId,:StepNumber, GETDATE(),:InsertedBy, :sessionId, :formUid)