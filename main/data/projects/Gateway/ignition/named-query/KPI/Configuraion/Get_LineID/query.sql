select DISTINCT line_id as label, line_id as value
from moldToLine
where plant_id = :plant_id