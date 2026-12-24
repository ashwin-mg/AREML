SELECT 
	ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS Serial_No, 
	F.FaultKey,
	F.DowntimeType,
	F.LossType,
	F.FaultCode, 
	F.RootCause 
FROM CD2_FaultCodes F 
LEFT JOIN CD2_Class C ON F.ClassKey = C.ClassKey 
LEFT JOIN CD2_SubClass SC ON F.SubClassKey = SC.SubClassKey 
where Active = 1; 