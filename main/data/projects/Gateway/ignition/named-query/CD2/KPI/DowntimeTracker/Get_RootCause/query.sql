SELECT distinct TRIM(value) AS value, TRIM(value) AS label 
FROM [dbo].[CD2_FaultCodes]
CROSS APPLY STRING_SPLIT(RootCause, ',')
WHERE  FaultKey = :FaultKey ;
