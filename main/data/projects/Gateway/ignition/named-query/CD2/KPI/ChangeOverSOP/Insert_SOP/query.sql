INSERT INTO dbo.CD2_ChangeOverSOP
    (StepKey, PlantKey, LineKey, MachineKey ,MoldName, FormId, StepNumber,EntryTimestamp,  Itemcode  ,InsertedBy, sessionId, formUid)
VALUES
    (:StepKey,:PlantId,:LineId,:machineId ,:MoldName,:FormId,:StepNumber, GETDATE(), :itemCode  , :InsertedBy, :sessionId, :formUid)