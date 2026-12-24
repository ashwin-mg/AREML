INSERT INTO [dbo].[FaultCodes]
           ([SectionKey]
           ,[SubSectionKey]
           ,[EquipmentKey]
           ,[FaultCode]
           ,[DowntimeType]
           ,[Description]
           ,[SubStation])
     VALUES
           (:Section
           ,:SubSection
           ,:Equipment
           ,:FaultCode
           ,:DowntimeType
           ,:Description
           ,:SubStation)