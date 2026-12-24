SELECT 
    COUNT(*) AS TotalLogs,
    SUM(CASE WHEN LogLevel = 'ERROR' THEN 1 ELSE 0 END) AS ErrorCount,
    SUM(CASE WHEN LogLevel = 'WARN' THEN 1 ELSE 0 END) AS WarnCount
FROM GatewayLogs
WHERE LogTimestamp >= DATEADD(HOUR, -8, GETDATE());