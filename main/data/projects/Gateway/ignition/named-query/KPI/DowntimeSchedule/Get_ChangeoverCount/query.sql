WITH data AS (
    SELECT
        line,
        [Type], 
        ActionDate,
        A, B, C
    FROM DowntimeSchedule
    WHERE actiondate =  cast(:actionDate as date) and enable = 1 AND line =  :line 
	
),
master_data AS (
    SELECT 
        Line,
        Shift,
        ISNULL([typechange], 0)     AS TypeChange,
        ISNULL([variantchange], 0)  AS VariantChange,
        ISNULL([corking], 0)        AS Corking,
        ISNULL([handingover], 0)    AS HandingOver,
        ISNULL([pm], 0)             AS PM,
        ISNULL([jh], 0)             AS JH
    FROM (
            SELECT 
                line,
                Type,
                'A' AS Shift, A AS Value
            FROM data

            UNION ALL
            SELECT 
                line,
                Type,
                'B', B
            FROM data

            UNION ALL
            SELECT 
                line,
                Type,
                'C', C
            FROM data
    ) AS src
    PIVOT (
        SUM(Value)
        FOR Type IN ([typechange],[variantchange],[corking],
                     [handingover],[pm],[jh])
    ) AS pvt
)
SELECT shift,isnull(VariantChange/20,0 )as variantChangeCount,
isnull(TypeChange/60,0) as typeChangeCount
FROM master_data
where shift like  :shift 
;
