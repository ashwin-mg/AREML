select distinct(LossType) as value, LossType as label
from CD2_FaultCodes
where DowntimeType=:DowntimeType and Active = 1
