DECLARE @LineList NVARCHAR(MAX) = :linekey;
 
WITH LineKeys AS (

    SELECT TRY_CAST(value AS INT) AS LineKey

    FROM STRING_SPLIT(@LineList, ',')

    WHERE TRY_CAST(value AS INT) IS NOT NULL

)

SELECT 

    REPLACE(m.machineName, '-', '') AS value,

    m.machineName AS label

FROM cd2_machines m

WHERE m.linekey IN (SELECT LineKey FROM LineKeys);
 