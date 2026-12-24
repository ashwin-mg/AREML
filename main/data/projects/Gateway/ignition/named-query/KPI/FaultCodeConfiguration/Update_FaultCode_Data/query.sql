UPDATE [dbo].[FaultCodes]
SET
    [LineKey]            = :LineKey 
    ,[EquipmentKey]       = :Equipment
    ,[FaultCode]          = :FaultCode
    ,[DowntimeType]       = :DowntimeType
    ,[LossType]           = :LossType
    ,[Description]        = :Description
    ,[UpdatedTimeStamp]   = GETDATE()
    ,[UpdatedBy]   =  :userName 
WHERE
    enabled = 1
And [SectionKey] = :Section
AND (
	SubSectionKey = :SubSection
	OR (:SubSection IS NULL AND SubSectionKey IS NULL)
	)
AND [FaultCode]  = :FaultCode