SELECT EquipmentKey
FROM equipments
WHERE
LOWER(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(
Equipment,' ',''),'-',''),'&',''),'(',''),')',''),'.',''),'/',''),'_',''))
=
LOWER(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(
:Equipment,' ',''),'-',''),'&',''),'(',''),')',''),'.',''),'/',''),'_',''));