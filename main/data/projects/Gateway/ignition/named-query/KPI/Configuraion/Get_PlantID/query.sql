select DISTINCT plant_id as value, p.PlantDesc  as label
from ItemCodeToLine as i join plant as p on i.plant_id = p.plantkey;