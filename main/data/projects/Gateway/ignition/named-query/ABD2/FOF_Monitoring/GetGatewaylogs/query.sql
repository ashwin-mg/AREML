SELECT TOP 1000
    Id,
    LogTimestamp,
    LogLevel,
    LoggerName,
    Marker,
    Message,
    Exception,
    Source,
    GatewayName,
    GatewayAddress
FROM GatewayLogs
WHERE LogTimestamp >= DATEADD(HOUR, -8, GETDATE())
	AND lower(LogLevel) IN ('error','warn')
ORDER BY LogTimestamp DESC;