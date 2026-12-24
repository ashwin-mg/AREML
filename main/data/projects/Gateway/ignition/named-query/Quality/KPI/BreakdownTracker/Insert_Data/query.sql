INSERT INTO [dbo].[DowntimeTracker]
           ([SectionKey]
           ,[SubSectionKey]
           ,[LineKey]
           ,[EquipmentKey]
           ,[StartTime]
           ,[Shift]
           ,[ItemCode]
           ,[StdCycleTime])
     VALUES
           (:Sectionkey
           ,:SubsecKey
           ,:LineKey
           ,:EquipmentKey
           ,:StartTime
           ,:Shift
           ,:ItemCode
           ,:StdCycleTime)