"""
ABD2.alertHistory_1
===================
Historical alert datasets for the PLP Strip Casting dashboard.

Source of data
    Recorded Ignition Tag Historian samples only (no live tag reads).
    LSL / REF / USL are read from table StripCasting_ProcessSpecification.

Alert definition
    A recorded sample ABOVE the upper limit (USL)  ->  isAbove = 1.

Public functions
    getAlertHistory()  Dataset (time, parameter, event, isAbove)
                       Last 5 alerts, however old. Used by the dashboard table.
    getAlertDetails()  Dataset (time, parameter, event, USL, LSL, isAbove)
                       Same last 5 alerts, with the upper and lower limit.
    getShiftAlerts()   Dataset (time, parameter, event, USL, LSL, isAbove)
                       Latest 60 alerts from shift start to now.
    getTotalAlerts()   Number of alerts in the dashboard table (max 5).

Event text examples
    498 degC > spec (480 +/- 15 degC)      limits symmetric around REF
    31.4 degC > spec (32-38 degC)          limits not symmetric

The source is ASCII only; special characters are written as \\u escapes.
"""

# ============================================================== configuration
DB_NAME = "localhost_Dev"                        # database connection name
SPEC_TABLE = "StripCasting_ProcessSpecification"

BASE = "[default]Edge Nodes/AREML/ABD2/P02/SEC01/SUBSEC01/SC"
SHIFT_START_TAG = BASE + "ShiftStart"

TOP_N = 5                                    # alerts in the dashboard table
SHIFT_TOP_N = 60                             # alerts returned by getShiftAlerts
MAX_LOOKBACK_DAYS = 3650                     # how far back the top-5 functions search
FALLBACK_SHIFT_HOURS = 8                     # used if the ShiftStart tag cannot be read
DISTINCT_PARAMETERS = False                  # True: only the latest alert per parameter

HEADERS = ["time", "parameter", "event", "isAbove"]
HEADERS_DETAILS = ["time", "parameter", "event", "USL", "LSL", "isAbove"]

DEG_C = u"\u00b0C"
RPM = u"rpm"

LOGGER = system.util.getLogger("ABD2.alertHistory")

# (display name, historian tag path, unit, ParameterName aliases in the specification table)
PARAMS = [
    ("Pre Melt Pot Temp",   BASE + "kpi_strip_premeltpot_temp", DEG_C,
     ["Pre Melt Pot Temperature", "Pre Melt Pot Temp"]),
    ("Feed Line Temp",      BASE + "kpi_strip_feedline_temp",   DEG_C,
     ["Feed Line Temperature", "Feed Line Temp"]),
    ("Casting Lead Pot",    BASE + "kpi_strip_leadpot_temp",    DEG_C,
     ["Casting Lead Pot Temperature", "Casting Lead Pot"]),
    ("Tundish Temp",        BASE + "kpi_strip_tundish_temp",    DEG_C,
     ["Tundish Temperature", "Tundish Temp"]),
    ("Lip Temp",            BASE + "kpi_strip_lip_temp",        DEG_C,
     ["Lip Temperature", "Lip Temp"]),
    ("Outlet Water Temp",   BASE + "kpi_strip_outlet_water",    DEG_C,
     ["Cooling Water Outlet Temperature", "Cooling Water Outlet Temp", "Outlet Water Temp"]),
    ("Drum Speed (Ref)",    BASE + "kpi_strip_drum_speed",      RPM,
     ["Drum Speed (Reference)", "Drum Speed (Ref)"]),
    ("Slitter Speed (Ref)", BASE + "kpi_strip_slitter_speed",   RPM,
     ["Slitter Speed (Reference)", "Slitter Speed (Ref)"]),
]


# ======================== helpers
def _normalise(value):
    """Lower-case alphanumeric key, so names match regardless of case, spaces, brackets."""
    try:
        value = unicode(value)
    except:
        value = str(value)
    return "".join(ch for ch in value.lower() if ch.isalnum())


def _number(value):
    """float(value) or None."""
    try:
        return None if value is None else float(value)
    except:
        return None


def _displayNumber(value):
    """498.0 -> '498', 31.4 -> '31.4'."""
    number = float(value)
    if number == int(number):
        return unicode(int(number))
    return (u"%.3f" % number).rstrip("0").rstrip(".")


def _shiftStart():
    """Shift start from the ShiftStart tag (text or date); falls back to the last N hours."""
    try:
        start = system.tag.readBlocking([SHIFT_START_TAG])[0].value
        if isinstance(start, basestring):
            start = system.date.parse(
                start.replace(u"\u202f", " ").replace(u"\xa0", " ").strip(),
                "MMM d, yyyy, h:mm:ss a")
        if start is not None:
            return start
    except Exception as exc:
        LOGGER.warn("ShiftStart not readable, using last %d hours: %s"
                    % (FALLBACK_SHIFT_HOURS, str(exc)))
    return system.date.addHours(system.date.now(), -FALLBACK_SHIFT_HOURS)


# ============================================================== specification
def _loadSpecifications(db):
    """{normalised ParameterName: (LSL, REF, USL)} from the specification table."""
    records = system.db.runPrepQuery(
        "SELECT ParameterName, REF, USL, LSL FROM " + SPEC_TABLE, [], db)
    specs = {}
    for row in records:
        specs[_normalise(row["ParameterName"])] = (
            _number(row["LSL"]), _number(row["REF"]), _number(row["USL"]))
    return specs


def _findSpec(specs, aliases):
    """Exact (normalised) alias match first, then a partial match."""
    for alias in aliases:
        key = _normalise(alias)
        if key in specs:
            return specs[key]
    for alias in aliases:
        key = _normalise(alias)
        for specKey in specs:
            if key and (key in specKey or specKey in key):
                return specs[specKey]
    return None


def _specText(lsl, ref, usl, unit):
    """'480 +/- 15 degC' when the limits are symmetric around REF, else '32-38 degC'."""
    suffix = u" " + unit
    if ref is not None and abs((usl - ref) - (ref - lsl)) < 1e-6:
        return u"%s \u00b1 %s%s" % (_displayNumber(ref), _displayNumber(usl - ref), suffix)
    return u"%s\u2013%s%s" % (_displayNumber(lsl), _displayNumber(usl), suffix)


# ============================================================== history search
def _aboveAlerts(name, path, lsl, ref, usl, unit, end, start, limit):
    """Latest `limit` above-USL samples of one tag, newest first.
    Row: [time, parameter, event, USL, LSL, 1]

    start given  -> only the range start..end (one historian query).
    start None   -> searches backwards in growing slices (1, 2, 4, 8 ... days)
                    until `limit` alerts are found or MAX_LOOKBACK_DAYS is reached."""
    found = []
    seen = set()
    sliceEnd = end
    days = 1

    while True:
        sliceStart = start if start is not None else system.date.addDays(end, -days)
        try:
            history = system.tag.queryTagHistory(
                paths=[path], startDate=sliceStart, endDate=sliceEnd,
                returnSize=-1, returnFormat="Wide", includeBoundingValues=False)
        except Exception as exc:
            LOGGER.warn("Historian query failed for %s: %s" % (name, str(exc)))
            return found

        rowCount = 0 if history is None else history.getRowCount()
        for r in range(rowCount - 1, -1, -1):                 # newest sample first
            sampleTime = history.getValueAt(r, 0)
            value = _number(history.getValueAt(r, 1))
            if sampleTime is None or value is None or sampleTime > end:
                continue
            if start is not None and sampleTime < start:
                continue
            stamp = sampleTime.getTime()
            if stamp in seen:                                 # boundary sample of two slices
                continue
            if value > usl:                                   # above the upper limit
                seen.add(stamp)
                event = u"%s %s > spec (%s)" % (
                    _displayNumber(value), unit, _specText(lsl, ref, usl, unit))
                found.append([sampleTime, name, event, usl, lsl, 1])
                if len(found) >= limit:
                    return found

        if start is not None or days >= MAX_LOOKBACK_DAYS:
            return found
        sliceEnd = sliceStart                                 # next slice ends where this began
        days = min(days * 2, MAX_LOOKBACK_DAYS)


def _collect(start, end, db, limit, distinct):
    """Above-USL alerts of all parameters, newest first, at most `limit`.
    Row: [time, parameter, event, USL, LSL, isAbove]"""
    end = end or system.date.now()
    specs = _loadSpecifications(db)
    alerts = []

    for name, path, unit, aliases in PARAMS:
        spec = _findSpec(specs, aliases)
        if spec is None:
            LOGGER.warn("No %s row matched: %s" % (SPEC_TABLE, name))
            continue
        lsl, ref, usl = spec
        if lsl is None or usl is None:
            LOGGER.warn("Missing or invalid LSL/USL for: " + name)
            continue

        found = _aboveAlerts(name, path, lsl, ref, usl, unit, end, start, limit)
        if not found:
            LOGGER.info("No above-USL sample found in history for: " + name)
        alerts.extend(found[:1] if distinct else found)

    alerts.sort(key=lambda row: row[0], reverse=True)
    return alerts[:limit]


# ============================================================== public datasets
def getAlertHistory(start=None, end=None, db=DB_NAME):
    """Dataset (time, parameter, event, isAbove): the last 5 above-USL alerts, newest first.
    Older alerts are searched for when the latest samples are all within limits."""
    rows = _collect(start, end, db, TOP_N, DISTINCT_PARAMETERS)
    return system.dataset.toDataSet(HEADERS, [[r[0], r[1], r[2], r[5]] for r in rows])


def getAlertDetails(start=None, end=None, db=DB_NAME):
    """Dataset (time, parameter, event, USL, LSL, isAbove): the same last 5 alerts
    as getAlertHistory, with the upper and lower limit of each parameter."""
    rows = _collect(start, end, db, TOP_N, DISTINCT_PARAMETERS)
    return system.dataset.toDataSet(HEADERS_DETAILS, rows)


def getShiftAlerts(top=SHIFT_TOP_N, db=DB_NAME):
    """Dataset (time, parameter, event, USL, LSL, isAbove): the latest `top` (60)
    above-USL records of all parameters from shift start to now, newest first."""
    rows = _collect(_shiftStart(), system.date.now(), db, top, False)
    return system.dataset.toDataSet(HEADERS_DETAILS, rows)


def getTotalAlerts(db=DB_NAME):
    """Number of alerts listed in the dashboard table (max 5), for the TOTAL ALERTS label."""
    return getAlertHistory(db=db).getRowCount()