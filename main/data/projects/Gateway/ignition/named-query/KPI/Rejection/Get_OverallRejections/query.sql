DECLARE @LineList NVARCHAR(MAX) = :linekey;

WITH LineKeys AS (
    SELECT TRY_CAST(value AS INT) AS linekey
    FROM STRING_SPLIT(@LineList, ',')
    WHERE TRY_CAST(value AS INT) IS NOT NULL
)

SELECT
    CAST([Date] AS DATE) AS [Date],
    Shift AS Shift,

    SUM(
        CASE
            WHEN RejectType = 'group'
            THEN RejectionCount
            ELSE 0
        END
    ) AS [Group],
    
    
    SUM(
        CASE
            WHEN RejectType = 'Mesh'
            THEN RejectionCount
            ELSE 0
        END
    ) AS [Mesh],
    
    SUM(
        CASE
            WHEN RejectType = 'Grids'
            THEN RejectionCount
            ELSE 0
        END
    ) AS [Grids],

    SUM(
        CASE
            WHEN RejectType = 'duf'
            THEN RejectionCount
            ELSE 0
        END
    ) AS [DUF],

    SUM(
        CASE
            WHEN RejectType = 'plates'
             AND FaultCode = '+ve Plate'
            THEN RejectionCount
            ELSE 0
        END
    ) AS [+ve Plates],

    SUM(
        CASE
            WHEN RejectType = 'plates'
             AND FaultCode = '-ve Plate'
            THEN RejectionCount
            ELSE 0
        END
    ) AS [-ve Plates],

    SUM(
        CASE
            WHEN RejectType = 'plates'
            THEN RejectionCount
            ELSE 0
        END
    ) AS [Total Plates],
    
    SUM(
        CASE
            WHEN RejectType = 'Plates'
             AND PlateType = 'NEG'
            THEN RejectionCount
            ELSE 0
        END
    ) AS [NEG Plates],

    SUM(
        CASE
            WHEN RejectType = 'Plates'
             AND PlateType = 'POS'
            THEN RejectionCount
            ELSE 0
        END
    ) AS [POS Plates],

    SUM(
        CASE
            WHEN RejectType = 'Plates'
            THEN RejectionCount
            ELSE 0
        END
    ) AS [Total Plates Pasting]

FROM [AREML].[dbo].[RejectionTracker]

WHERE
(
    @LineList IS NULL
    OR @LineList = ''
    OR LineKey IN (
        SELECT linekey
        FROM LineKeys
    )
)
AND [Date] BETWEEN CAST(:starttime AS DATE)
               AND CAST(:endtime AS DATE)

AND SectionKey = TRY_CONVERT(INT, :section)

AND (
 	SectionKey = 2 OR
    NULLIF(LTRIM(RTRIM(:subsection)), '') IS NULL
    OR SubSectionKey = TRY_CONVERT(
        INT,
        NULLIF(LTRIM(RTRIM(:subsection)), '')
    )
)

GROUP BY
    CAST([Date] AS DATE),
    Shift

ORDER BY
    [Date];