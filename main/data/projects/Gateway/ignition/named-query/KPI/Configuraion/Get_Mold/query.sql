select battery_type as value, battery_type as label
from moldToLine
where line_id = :lineID and plant_id = :plantID