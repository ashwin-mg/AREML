# ─────────────────────────────────────────────────────────
#  Server Reboot Detector — Gateway Startup Script
#  Runs once every time Ignition Gateway starts
# ─────────────────────────────────────────────────────────

TAG_LAST_REBOOT    = "[default]ServerMonitor/Last_Reboot_Time"
TAG_UNPLANNED      = "[default]ServerMonitor/Unplanned_Reboot_Detected"
TAG_REBOOT_LOG     = "[default]ServerMonitor/Reboot_Log"
TAG_UPTIME_HOURS   = "[default]ServerMonitor/Server_Uptime_Hours"

# If OS uptime is less than this many seconds → reboot just happened
REBOOT_WINDOW_SECS = 300   # 5 minutes

logger = system.util.getLogger("RebootMonitor")

try:
    from java.lang.management import ManagementFactory

    # ── Get OS uptime ─────────────────────────────────────
    # RuntimeMXBean.getUptime() = JVM uptime in milliseconds
    # Since Ignition just started, JVM uptime ≈ OS uptime
    jvm_uptime_ms  = ManagementFactory.getRuntimeMXBean().getUptime()
    uptime_secs    = jvm_uptime_ms / 1000.0
    uptime_hours   = round(uptime_secs / 3600.0, 2)

    # ── Calculate approximate last reboot time ────────────
    now            = system.date.now()
    reboot_time    = system.date.addSeconds(now, -int(uptime_secs))

    logger.info("Gateway started. OS uptime: %s hours" % uptime_hours)

    # ── Determine if this was an unplanned reboot ─────────
    # Logic: if OS uptime is very short, machine just rebooted
    # AND Ignition is starting (this script is running)
    # = unplanned reboot occurred
    unplanned = uptime_secs < REBOOT_WINDOW_SECS

    if unplanned:
        msg = "UNPLANNED REBOOT detected at %s (uptime was only %s seconds)" % (
              system.date.format(now, "yyyy-MM-dd HH:mm:ss"),
              int(uptime_secs))
        logger.warn(msg)
    else:
        msg = "Ignition restarted normally. Server uptime: %s hours. Reboot at: %s" % (
              uptime_hours,
              system.date.format(reboot_time, "yyyy-MM-dd HH:mm:ss"))
        logger.info(msg)

    # ── Write tags ────────────────────────────────────────
    system.tag.writeBlocking(
        [TAG_LAST_REBOOT, TAG_UNPLANNED,
         TAG_REBOOT_LOG,  TAG_UPTIME_HOURS],
        [reboot_time, unplanned,
         msg,         uptime_hours]
    )

except Exception as e:
    logger = system.util.getLogger("RebootMonitor")
    logger.error("RebootMonitor error: " + str(e))