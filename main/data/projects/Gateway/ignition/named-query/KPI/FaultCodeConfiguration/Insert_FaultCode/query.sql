INSERT INTO [dbo].[FaultCodes]
           ([SectionKey]
           ,[SubSectionKey]
           ,[LineKey]
           ,[EquipmentKey]
           ,[FaultCode]
           ,[DowntimeType]
           ,[LossType]
           ,[Description]
           ,[SubStation]
           ,[CreatedBy]
           ,Enabled)
     VALUES
           (:Section
           ,:SubSection
           ,:LineKey
           ,:Equipment
           ,:FaultCode
           ,:DowntimeType 
           ,:LossType 
           ,:Description
           ,:SubStation
           ,:UserName
           ,1)
                    