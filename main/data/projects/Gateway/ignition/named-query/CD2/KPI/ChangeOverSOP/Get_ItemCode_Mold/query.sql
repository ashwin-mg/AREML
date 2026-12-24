SELECT DISTINCT
    item_code AS value,
    item_code AS label
FROM CD2_ItemCodeData
WHERE UPPER(:MoldName) LIKE '%' + UPPER(MoldName) + '%';