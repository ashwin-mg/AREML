IF NOT EXISTS
(
    SELECT 1
    FROM GatewayLogs
    WHERE LogHash = :LogHash
)
BEGIN

    INSERT INTO GatewayLogs
    (
        LogHash,
        LogTimestamp,
        LogLevel,
        LoggerName,
        Marker,
        Message,
        Exception,
        Source,
        Properties,
        GatewayName,
        GatewayAddress
    )
    VALUES
    (
        :LogHash,
        :LogTimestamp,
        :LogLevel,
        :LoggerName,
        :Marker,
        :Message,
        :Exception,
        :Source,
        :Properties,
        :GatewayName,
        :GatewayAddress
    )

END