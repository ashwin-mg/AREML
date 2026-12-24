SELECT Distinct LossType as value , LossType as label
FROM CD2_FaultCodes
Where DowntimeType =  :DtType  and Active = 1
