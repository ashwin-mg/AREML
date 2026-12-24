SELECT
    COALESCE(
        SUM(CASE
            WHEN UPPER(rt.RejectType) = 'GROUP'
            THEN rt.RejectionCount
            ELSE 0
        END),0
    ) AS GroupRejectionCount,

    COALESCE(
        SUM(CASE
            WHEN UPPER(rt.RejectType) = 'DUF'
            AND UPPER(rt.station) = 'SCT1'
            THEN rt.RejectionCount
            ELSE 0
        END),0
    ) AS Duf_SCT1_RejectionCount,

    COALESCE(
        SUM(CASE
            WHEN UPPER(rt.RejectType) = 'DUF'
            AND UPPER(rt.station) = 'SCT2'
            THEN rt.RejectionCount
            ELSE 0
        END),0
    ) AS Duf_SCT2_RejectionCount,
    
    COALESCE(
        SUM(CASE
            WHEN UPPER(rt.RejectType) = 'DUF'
            AND UPPER(rt.station) <> 'SCT2' 
            AND UPPER(rt.station) <> 'SCT1' 
            THEN rt.RejectionCount
            ELSE 0
        END),0
    ) AS Duf_OtherStation_RejectionCount,

    COALESCE(
        SUM(CASE
            WHEN UPPER(rt.faultCode) = '+VE PLATE'
            THEN rt.RejectionCount
            ELSE 0
        END),0
    ) AS PositivePlateRejectionCount,

    COALESCE(
        SUM(CASE
            WHEN UPPER(rt.faultCode) = '-VE PLATE'
            THEN rt.RejectionCount
            ELSE 0
        END),0
    ) AS NegativePlateRejectionCount,
     COALESCE(
        SUM(CASE
            WHEN UPPER(rt.faultCode) in ('Qa weld sample','Qa depth of melt')
            THEN rt.RejectionCount
            ELSE 0
        END),0
    ) AS QADufRejectionCount,
    COALESCE(
        SUM(CASE
            WHEN UPPER(rt.faultCode) = 'QA sample Groups'
            THEN rt.RejectionCount
            ELSE 0
        END),0
    ) AS QAGroupRejectionCount
    

FROM RejectionTracker rt
INNER JOIN Line L
    ON rt.LineKey = L.LineKey

WHERE
    rt.[Date] >= CAST(:startDate AS DATE)
    AND rt.[Date] < CAST(:endDate AS DATE)

    AND L.LineKey = :lineKey

    AND (
        :shift = ''
        OR :shift IS NULL
        OR rt.Shift IN (
            SELECT TRIM(value)
            FROM STRING_SPLIT(:shift, ',')
        )
    )