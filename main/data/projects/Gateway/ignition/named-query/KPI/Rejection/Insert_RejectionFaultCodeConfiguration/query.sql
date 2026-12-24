INSERT INTO RejectionFaultCodes 
           ([Station]
           ,[FaultCode]
           ,[RejectionType]
           ,[Description], 
           [SectionKey],
           [SubSectionKey],
           [Pos_Neg])
     VALUES
           (:Station
           ,:FaultCode
           ,:RejectionType
           ,:Description, 
           :sectionKey,
           :subsectionKey,
           :pos_neg)