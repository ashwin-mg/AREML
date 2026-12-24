select D.DowntimeID as DowntimeID,D.EntryTimeStamp as TimeStamp,D.StartTime AS StartTime,D.CreatedBy AS CreatedBy, F.FaultCode as FaultCode, D.FaultCode as FaultKey, D.Comments as Comments
From DowntimeTracker D
INNER JOIN FaultCodes F ON D.FaultCode = F.FaultKey

where ((D.LineKey=:LineKey AND D.SectionKey = :SectionKey and D.EquipmentKey = :EquipmentKey and D.DowntimeType = :DowntimeType and (D.SubSectionKey = :SubSectionKey OR D.SubSectionKey IS NULL)) 
OR (D.LineKey=:LineKey AND D.SectionKey =:SectionKey AND D.SubSectionKey IS NULL AND D.EquipmentKey IS NULL AND D.DowntimeType=:DowntimeType)
OR (D.LineKey=:LineKey AND D.SectionKey =:SectionKey AND D.SubSectionKey = :SubSectionKey AND D.EquipmentKey IS NULL AND D.DowntimeType=:DowntimeType))
AND D.EndTime is NULL
