SELECT DISTINCT 
    item_code AS value, 
    item_code + ' - ' + ISNULL(description, '') AS label
FROM CD2_ItemCodeData
WHERE Enabled = 1
AND (
        LOWER(REPLACE(MoldName, ' ', '')) 
            LIKE '%' + LOWER(REPLACE(LEFT(:MoldName, CHARINDEX('(', :MoldName + '(') - 1), ' ', '')) + '%'

        OR NOT EXISTS (
            SELECT 1 
            FROM CD2_ItemCodeData
            WHERE Enabled = 1
            AND LOWER(REPLACE(MoldName, ' ', '')) 
                LIKE '%' + LOWER(REPLACE(LEFT(:MoldName, CHARINDEX('(', :MoldName + '(') - 1), ' ', '')) + '%'
        )
    )
ORDER BY item_code;
