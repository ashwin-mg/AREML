select cycle_time
from moldToLine
where plant_id = :plantID and line_id =:lineID and battery_type = :mold;