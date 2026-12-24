select distinct(FaultCode) as value, FaultCode as label
from CD2_FaultCodes
where DowntimeType=:DowntimeType
AND LossType = :LossType;