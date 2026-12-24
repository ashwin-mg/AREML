#####################################################################################################################
# Author: Akash
# Timestamp: 06/05/2026
# Modified By: 
# Description: Windows Server Monitor (Pure Java) + NIC Throughput — Gateway Timer Script (merged)
#####################################################################################################################
import math 
# ── CONFIG: CPU/RAM/DISK ──────────────────────────────────
CPU_THRESHOLD  = 85.0
RAM_THRESHOLD  = 80.0
DISK_THRESHOLD = 80.0
CPU_SUSTAIN_MS = 5 * 60 * 1000
DISK_DRIVE     = "C:\\"

basepath = '[Software_Health_Monitoring]L0-Infrastructure_Monitoring/'

# ── CONFIG: SERVER ──────────────────────────────────────────
TAG_CPU       = basepath + "CPU_Percent"
TAG_RAM       = basepath + "RAM_Percent"
TAG_DISK      = basepath + "Disk_Percent"
TAG_CPU_ALT   = basepath + "CPU_Alert_Active"
TAG_RAM_ALT   = basepath + "RAM_Alert_Active"
TAG_DISK_ALT  = basepath + "Disk_Alert_Active"
TAG_CPU_SINCE = basepath + "CPU_High_Since"
TAG_POLL_TIME = basepath + "LastPollTime"

# ── CONFIG: NIC ─────────────────────────────────────────────
SPIKE_MULTIPLIER = 3.0
DROP_THRESHOLD   = 10.0
TAG_RX        = basepath + "NIC_RX_KBps"
TAG_TX        = basepath + "NIC_TX_KBps"
TAG_TOTAL     = basepath + "NIC_Total_KBps"
TAG_SPIKE     = basepath + "NIC_Spike_Active"
TAG_DROP      = basepath + "NIC_Drop_Active"
TAG_PREV_RX   = basepath + "NIC_Prev_RX_Bytes"
TAG_PREV_TX   = basepath + "NIC_Prev_TX_Bytes"
TAG_PREV_TIME = basepath + "NIC_Prev_Poll_Time"
TAG_BASELINE  = basepath + "NIC_Baseline_KBps"

# ── CONFIG: HISTORY DATASET ─────────────────────────────────
TAG_HISTORY   = basepath + "History_Dataset"

#TAG_CPU       = "[default]ServerMonitor/CPU_Percent"
#TAG_RAM       = "[default]ServerMonitor/RAM_Percent"
#TAG_DISK      = "[default]ServerMonitor/Disk_Percent"
#TAG_CPU_ALT   = "[default]ServerMonitor/CPU_Alert_Active"
#TAG_RAM_ALT   = "[default]ServerMonitor/RAM_Alert_Active"
#TAG_DISK_ALT  = "[default]ServerMonitor/Disk_Alert_Active"
#TAG_CPU_SINCE = "[default]ServerMonitor/CPU_High_Since"
#TAG_POLL_TIME = "[default]ServerMonitor/LastPollTime"
#
## ── CONFIG: NIC ────────────────────────────────────────────
#SPIKE_MULTIPLIER = 3.0    # alert if throughput > 3x baseline
#DROP_THRESHOLD   = 10.0   # alert if total drops below 10 KB/s
#
#TAG_RX        = "[default]ServerMonitor/NIC_RX_KBps"
#TAG_TX        = "[default]ServerMonitor/NIC_TX_KBps"
#TAG_TOTAL     = "[default]ServerMonitor/NIC_Total_KBps"
#TAG_SPIKE     = "[default]ServerMonitor/NIC_Spike_Active"
#TAG_DROP      = "[default]ServerMonitor/NIC_Drop_Active"
#TAG_PREV_RX   = "[default]ServerMonitor/NIC_Prev_RX_Bytes"
#TAG_PREV_TX   = "[default]ServerMonitor/NIC_Prev_TX_Bytes"
#TAG_PREV_TIME = "[default]ServerMonitor/NIC_Prev_Poll_Time"
#TAG_BASELINE  = "[default]ServerMonitor/NIC_Baseline_KBps"
#
# ── CONFIG: HISTORY DATASET (CPU, RAM, NIC — Disk excluded) ─
#TAG_HISTORY  = "[default]ServerMonitor/History_Dataset"


RETENTION_MS = 60 * 30 * 1000   # half hour
HIST_HEADERS = ["t_stamp", "CPU_Percent", "RAM_Percent", "NIC_Total_KBps"]


# ── METRIC FUNCTIONS: CPU / RAM / DISK (unchanged) ────────
def get_cpu_percent():
    from java.lang.management import ManagementFactory
    from com.sun.management import OperatingSystemMXBean
    osBean = ManagementFactory.getOperatingSystemMXBean()
    cpu = osBean.getSystemCpuLoad() * 100
    # getSystemCpuLoad can return -1 on first call — handle gracefully
    if cpu < 0:
        cpu = 0.0
    return round(cpu, 1)

def get_ram_percent():
    from java.lang.management import ManagementFactory
    from com.sun.management import OperatingSystemMXBean
    osBean = ManagementFactory.getOperatingSystemMXBean()
    total = osBean.getTotalPhysicalMemorySize()
    free  = osBean.getFreePhysicalMemorySize()
    return round(((total - free) / float(total)) * 100, 1)

def get_disk_percent():
    from java.io import File
    f     = File(DISK_DRIVE)
    total = f.getTotalSpace()
    free  = f.getUsableSpace()
    if total == 0:
        return 0.0
    return round(((total - free) / float(total)) * 100, 1)


# ── 5-MINUTE CPU SUSTAINED ALERT LOGIC (unchanged) ───────
def check_cpu_alert(cpu_pct):
    now_ms = system.date.toMillis(system.date.now())

    if cpu_pct > CPU_THRESHOLD:
        since_qv  = system.tag.readBlocking([TAG_CPU_SINCE])[0]
        since_val = since_qv.value

        # check how value coming in since_val and change the other casses.
        if since_val is None or str(since_val) in ("", "null", "None"):
            system.tag.writeBlocking([TAG_CPU_SINCE], [system.date.now()])
            return False
        else:
            since_ms = system.date.toMillis(since_val)
            elapsed  = now_ms - since_ms
            return elapsed >= CPU_SUSTAIN_MS
    else:
        system.tag.writeBlocking([TAG_CPU_SINCE], [None])
        return False


# ── NIC THROUGHPUT (unchanged, except adds a return value) ─
def get_netstat_bytes():
    """
    Runs netstat -e and parses the Bytes row.
    Returns (rx_bytes, tx_bytes) as longs.
    """
    from java.lang import ProcessBuilder
    from java.io import BufferedReader, InputStreamReader

    pb = ProcessBuilder(["netstat", "-e"])
    pb.redirectErrorStream(True)
    process = pb.start()
    reader  = BufferedReader(InputStreamReader(process.getInputStream()))

    rx = 0L
    tx = 0L
    line = reader.readLine()
    while line is not None:
        stripped = line.strip()
        if stripped.startswith("Bytes"):
            parts = stripped.split()
            if len(parts) >= 3:
                rx = long(parts[1])
                tx = long(parts[2])
            break
        line = reader.readLine()
    process.waitFor()
    return rx, tx


def monitor_nic():
    """
    Polls NIC counters, writes live tags, and returns total_kbps
    for history logging. Returns None on first run (no baseline yet)
    or if elapsed time is invalid — caller treats this as "no data this cycle".
    """
    nic_logger = system.util.getLogger("NICMonitor")

    try:
		now    = system.date.now()
		now_ms = system.date.toMillis(now)
		
		# Read current byte counters
		rx_now, tx_now = get_netstat_bytes()
		
		# Read previous values from tags
		prev_rx_qv   = system.tag.readBlocking([TAG_PREV_RX])[0]
		prev_tx_qv   = system.tag.readBlocking([TAG_PREV_TX])[0]
		prev_time_qv = system.tag.readBlocking([TAG_PREV_TIME])[0]
		baseline_qv  = system.tag.readBlocking([TAG_BASELINE])[0]
		
		prev_rx   = prev_rx_qv.value
		prev_tx   = prev_tx_qv.value
		prev_time = prev_time_qv.value
		baseline  = baseline_qv.value if baseline_qv.value else 0.0
		
		# First run — no previous values yet
		if prev_rx is None or prev_time is None:
		    system.tag.writeBlocking(
		        [TAG_PREV_RX, TAG_PREV_TX, TAG_PREV_TIME],
		        [rx_now, tx_now, now]
		    )
		    return None
		
		# Calculate elapsed time in seconds
		prev_ms  = system.date.toMillis(prev_time)
		elapsed  = (now_ms - prev_ms) / 1000.0
		
		if elapsed <= 0:
		    return None
		
		# Calculate throughput in KB/s
		rx_delta  = rx_now - prev_rx
		tx_delta  = tx_now - prev_tx
		
		# Handle counter rollover (max 32-bit = 4,294,967,295)
		if rx_delta < 0:
		    rx_delta = rx_delta + 4294967295L
		if tx_delta < 0:
		    tx_delta = tx_delta + 4294967295L
		
		rx_kbps    = round((rx_delta / elapsed) / 1024.0, 2)
		tx_kbps    = round((tx_delta / elapsed) / 1024.0, 2)
		total_kbps = round(rx_kbps + tx_kbps, 2)
		
		# ── SPIKE DETECTION ──────────────────────────────
		spike_active = False
		if baseline > 0 and total_kbps > (baseline * SPIKE_MULTIPLIER):
		    spike_active = True
		
		# ── DROP DETECTION ───────────────────────────────
		drop_active = False
		if total_kbps < DROP_THRESHOLD:
		    drop_active = True

        # ── WRITE ALL VALUES ─────────────────────────────
		system.tag.writeBlocking(
		    [TAG_RX, TAG_TX, TAG_TOTAL,
		     TAG_SPIKE, TAG_DROP,
		     TAG_PREV_RX, TAG_PREV_TX, TAG_PREV_TIME],
		    [rx_kbps, tx_kbps, total_kbps,
		     spike_active, drop_active,
		     rx_now, tx_now, now]
		)
		
		return total_kbps

    except Exception as e:
        nic_logger.error("NICMonitor error: " + str(e))
        return None


# ── ROLLING 1-HOUR HISTORY DATASET (CPU / RAM / NIC) ──────
def update_history_dataset(cpu, ram, nic_total_kbps):
    """
    nic_total_kbps will be 0.0 on the very first NIC poll (no baseline yet).
    """
    now    = system.date.now()
    now_ms = system.date.toMillis(now)

    current_qv = system.tag.readBlocking([TAG_HISTORY])[0]
    current_ds = current_qv.value

    if current_ds is None or current_ds.getRowCount() == 0:
        new_ds = system.dataset.toDataSet(HIST_HEADERS, [[now, cpu, ram, nic_total_kbps]])
    else:
        appended  = system.dataset.addRow(current_ds, [now, cpu, ram, nic_total_kbps])
        row_count = appended.getRowCount()

        expired_count = 0
        for i in range(row_count):
            row_ms = system.date.toMillis(appended.getValueAt(i, "t_stamp"))
            if (now_ms - row_ms) <= RETENTION_MS:
                break                      # first non-expired row — stop scanning
            expired_count += 1

        if expired_count == 0:
            new_ds = appended
        else:
            new_ds = system.dataset.deleteRows(appended, range(expired_count))

    system.tag.writeBlocking([TAG_HISTORY], [new_ds])


# ── MAIN ──────────────────────────────────────────────────
def main():
    logger = system.util.getLogger("WMIMonitor")
#    logger.info("WMIMonitor poll starting")

    try:
        cpu  = get_cpu_percent()
        ram  = get_ram_percent()
        disk = get_disk_percent()

#        logger.info("CPU: %s%%  RAM: %s%%  Disk: %s%%" % (cpu, ram, disk))

        cpu_alert  = check_cpu_alert(cpu)
        ram_alert  = ram  > RAM_THRESHOLD
        disk_alert = disk > DISK_THRESHOLD

        paths = [TAG_CPU, TAG_RAM, TAG_DISK,
                 TAG_CPU_ALT, TAG_RAM_ALT, TAG_DISK_ALT,
                 TAG_POLL_TIME]

        vals  = [cpu, ram, disk,
                 cpu_alert, ram_alert, disk_alert,
                 system.date.now()]

        system.tag.writeBlocking(paths, vals)

        # NIC monitor — returns None on first run / bad elapsed time
        nic_total_kbps = monitor_nic()
        if nic_total_kbps is None:
            nic_total_kbps = 0.0

        # History dataset — CPU, RAM, NIC total only (disk excluded)
        update_history_dataset(cpu, ram, nic_total_kbps)

    except Exception as e:
        logger.error("WMIMonitor error: " + str(e))

#####################################################################################################################
# Author        : Avin Kumar
# Created On    : 15/07/2026
# Modified By   :
# Modified On   :
# Description   : Retrieves Gateway log events, generates a unique hash for each log entry,
#                 and inserts new log records into the GatewayLogs database table using
#                 a Named Query. Prevents duplicate log insertion through LogHash.
#####################################################################################################################

def loggs_insertion():
	from com.inductiveautomation.ignition.gateway import IgnitionGateway
	from com.inductiveautomation.ignition.common.logging import LogQueryConfig
	import hashlib

	loggingManager = IgnitionGateway.get().getLoggingManager()

	query = LogQueryConfig.newBuilder().build()
	query.setLimit(100)

	events = loggingManager.queryLogEvents(query).getEvents()

	gatewayName = system.tag.readBlocking(["[System]Gateway/SystemName"])[0].value
	gatewayIP = IgnitionGateway.get().getRedundancyManager().getLocalAddress()

	inserted = 0
	failed = 0

	for event in events:

		timestamp = system.date.fromMillis(event.getTimestamp())
		level = str(event.getLevel())
		logger = event.getLoggerName()
		marker = str(event.getMarker()) if event.getMarker() else None
		message = event.getMessage()
		exception = event.getException()
		source = str(event.getSourceLocation()) if event.getSourceLocation() else None
		properties = str(event.getProperties()) if event.getProperties() else None

		hashText = "%s|%s|%s|%s|%s" % (
			event.getTimestamp(),
			level,
			logger,
			message,
			source
		)

		logHash = hashlib.md5(hashText.encode("utf-8")).hexdigest()

		try:

			system.db.execUpdate(
				"ABD2/FOF_Monitoring/InsertGatewaylogs",
				{
					"LogHash": logHash,
					"LogTimestamp": timestamp,
					"LogLevel": level,
					"LoggerName": logger,
					"Marker": marker,
					"Message": message,
					"Exception": exception,
					"Source": source,
					"Properties": properties,
					"GatewayName": gatewayName,
					"GatewayAddress": gatewayIP
				}
			)

			inserted += 1

		except Exception as e:
			failed += 1
			system.util.getLogger("GatewayLogs").error(str(e))
	return {
		"Inserted": inserted,
		"Failed": failed
	}

#####################################################################################################################
# Project       : FOF Monitoring
# Module        : Azure Injector Monitoring
# Author        : Avin Kumar
# Created On    : 15/07/2026
# Modified By   :
# Modified On   :
# Description   : Retrieves Azure Injector Tag Agent statistics, including connection status,
#                 messages pushed, failed messages, bytes transferred, queue status, publish
#                 rate, and daily Azure usage. The script calculates daily statistics based
#                 on the Azure reset time (05:30 AM) and returns the data for dashboard
#                 visualization and monitoring.
#####################################################################################################################

def azure_injector_data():
	
	def safeLong(value):
		"""Convert a value to long, returning 0 on None or bad conversion."""
		try:
		    if value is None:
		        return 0
		    return long(value)
		except:
		    return 0
	def isGoodQuality(qualifiedValue):
	    """True if a qualified value exists and its quality is good."""
	    try:
	        return qualifiedValue is not None and qualifiedValue.quality is not None and qualifiedValue.quality.isGood()
	    except:
	        return False
	
	def getFirstLastNonNull(historyDataset, columnName, rowCount):
	    """Scan forward for first non-null value and backward for last non-null value."""
	    firstValue = 0
	    lastValue = 0
	    for rowIndex in range(rowCount):
	        cellValue = historyDataset[rowIndex][columnName]
	        if cellValue is not None:
	            firstValue = safeLong(cellValue)
	            break
	    for rowIndex in range(rowCount - 1, -1, -1):
	        cellValue = historyDataset[rowIndex][columnName]
	        if cellValue is not None:
	            lastValue = safeLong(cellValue)
	            break
	    return firstValue, lastValue
	
	def buildAgentBasePath(agentName):
	    return "[Azure Injector]Azure Injector Info/IoT Hub/%s/" % agentName
	# ---- Time window: today 05:30, or yesterday 05:30 if before that time now ----
	now = system.date.now()
	today530 = system.date.setTime(now, 5, 30, 0)
	if now.before(today530):
	    startTime = system.date.addDays(today530, -2)
	else:
	    startTime = today530
	# prod : ["AREML_Test", "CD2_Test"] dev : ["AREML", "CD2"]
	agentNames = ["AREML_Test", "CD2_Test"] 
	
	headers = [
	    "TagAgent",
	    "Status",
	    "MessagesToday",
	    "FailedToday",
	    "BytesToday(MB)",
	    "AzureUsage",
	    "Queue",
	    "Msgpersec",
	    "Bytespersec",
	    "LastOnline",
	    "LastOffline"
	]
	
	liveTagSuffixes = [
	    "Online",
	    "Messages Queued",
	    "Messages Per Second",
	    "Bytes Per Second",
	    "Online DateTime",
	    "Offline DateTime"
	]
	historyTagSuffixes = ["Messages Pushed", "Messages Failed", "Bytes Pushed"]
	
	# ---- Build paths for ALL agents up front so we can batch the reads ----
	liveTagPaths = []
	historyTagPaths = []
	for agentName in agentNames:
	    agentBasePath = buildAgentBasePath(agentName)
	    liveTagPaths.extend([agentBasePath + suffix for suffix in liveTagSuffixes])
	    historyTagPaths.extend([agentBasePath + suffix for suffix in historyTagSuffixes])
	
	# ---- Live tag read: guarded in case the provider itself is unavailable (e.g. dev) ----
	try:
	    liveTagResults = system.tag.readBlocking(liveTagPaths)
	except:
	    liveTagResults = [None] * len(liveTagPaths)
	
	# ---- Tag history query: guarded because missing/invalid tags can throw in dev ----
	historyDataset = None
	historyRowCount = 0
	
	try:
	    historyDataset = system.tag.queryTagHistory(
	        paths=historyTagPaths,
	        startDate=startTime,
	        endDate=now,
	        returnSize=-1,
	        returnFormat="Wide"
	    )
	
	    if historyDataset is not None:
	        historyRowCount = historyDataset.getRowCount()
	    else:
	        historyRowCount = 0
	
	except:
	    historyDataset = None
	    historyRowCount = 0
	
	
	resultRows = []
	
	for agentIndex, agentName in enumerate(agentNames):
	
	    liveOffset = agentIndex * len(liveTagSuffixes)
	
	    agentLiveValues = liveTagResults[
	        liveOffset:
	        liveOffset + len(liveTagSuffixes)
	    ]
	
	    (
	        onlineValue,
	        queueDepthValue,
	        msgPerSecValue,
	        bytesPerSecValue,
	        onlineDateTimeValue,
	        offlineDateTimeValue
	    ) = agentLiveValues
	
	    # If the core "Online" tag isn't good quality,
	    # the agent doesn't exist in this environment
	    # (e.g. dev) -> skip it.
	    if not isGoodQuality(onlineValue):
	        continue
	
	    pushedColumn = (
	        "Azure Injector Info/%s/Messages Pushed"
	        % agentName
	    )
	
	    failedColumn = (
	        "Azure Injector Info/%s/Messages Failed"
	        % agentName
	    )
	
	    bytesColumn = (
	        "Azure Injector Info/%s/Bytes Pushed"
	        % agentName
	    )
	
	    messagesToday = 0
	    failedToday = 0
	    bytesToday = 0
	
	    if historyDataset is not None and historyRowCount > 0:
	
	        try:
	
	            firstPushed, lastPushed = getFirstLastNonNull(
	                historyDataset,
	                pushedColumn,
	                historyRowCount
	            )
	
	            firstFailed, lastFailed = getFirstLastNonNull(
	                historyDataset,
	                failedColumn,
	                historyRowCount
	            )
	
	            firstBytes, lastBytes = getFirstLastNonNull(
	                historyDataset,
	                bytesColumn,
	                historyRowCount
	            )
	
	            messagesToday = max(
	                0,
	                lastPushed - firstPushed
	            )
	
	            failedToday = max(
	                0,
	                lastFailed - firstFailed
	            )
	
	            bytesToday = max(
	                0,
	                lastBytes - firstBytes
	            )
	
	        except:
	
	            messagesToday = 0
	            failedToday = 0
	            bytesToday = 0
	
	    bytesTodayMB = round(
	        bytesToday / 1024.0 / 1024.0,
	        2
	    )
	
	    azureUsage = int(
	        math.ceil(
	            bytesToday / 4096.0
	        )
	    )
	
	    resultRows.append([
	        agentName,
	
	        "Online"
	        if onlineValue.value
	        else "Offline",
	
	        messagesToday,
	
	        failedToday,
	
	        bytesTodayMB,
	
	        azureUsage,
	
	        queueDepthValue.value
	        if isGoodQuality(queueDepthValue)
	        else 0,
	
	        round(
	            float(msgPerSecValue.value),
	            2
	        )
	        if (
	            isGoodQuality(msgPerSecValue)
	            and msgPerSecValue.value is not None
	        )
	        else 0.0,
	
	        round(
	            float(bytesPerSecValue.value),
	            2
	        )
	        if (
	            isGoodQuality(bytesPerSecValue)
	            and bytesPerSecValue.value is not None
	        )
	        else 0.0,
	
	        system.date.format(
	            onlineDateTimeValue.value,
	            "yyyy-MM-dd HH:mm:ss"
	        )
	        if (
	            isGoodQuality(onlineDateTimeValue)
	            and onlineDateTimeValue.value is not None
	        )
	        else None,
	
	        system.date.format(
	            offlineDateTimeValue.value,
	            "yyyy-MM-dd HH:mm:ss"
	        )
	        if (
	            isGoodQuality(offlineDateTimeValue)
	            and offlineDateTimeValue.value is not None
	        )
	        else None
	    ])
	
	
	resultDataset = system.dataset.toDataSet(
	    headers,
	    resultRows
	)
	
	targetTagPath = (
	    "[Software_Health_Monitoring]"
	    "L5-Application_Monitoring/"
	    "Azureinjector_Details"
	)
	
	try:
	
	    writeResults = system.tag.writeBlocking(
	        [targetTagPath],
	        [resultDataset]
	    )
	
	    writeResult = writeResults[0]
	
	    if str(writeResult) != "Good":
	
	        logger = system.util.getLogger(
	            "AzureInjectorMonitoring"
	        )
	
	        logger.warn(
	            "Failed to write Azure Injector details "
	            "to tag %s: %s"
	            % (
	                targetTagPath,
	                str(writeResult)
	            )
	        )
	
	except Exception as e:
	
	    logger = system.util.getLogger(
	        "AzureInjectorMonitoring"
	    )
	
	    logger.error(
	        "Exception writing Azure Injector details "
	        "to tag %s: %s"
	        % (
	            targetTagPath,
	            str(e)
	        )
	    )