SELECT top 1 [Mold_id], [Sector]
FROM ItemCodeToLine
WHERE item_code= :item_code