BASE = "[default]Edge Nodes/AREML/ABD2/P02/SEC01/SUBSEC01/SC/"

# Get shift start time
def _shiftStart():
    try:
        v = system.tag.readBlocking([BASE + "ShiftStart"])[0].value
        if isinstance(v, basestring):
            v = system.date.parse(v.replace(u"\u202f", " ").replace(u"\xa0", " ").strip(), "MMM d, yyyy, h:mm:ss a")
        if v:
            return v
    except:
        pass
    return system.date.addHours(system.date.now(), -8)

# Convert to number
def _num(v):
    try:
        return float(v)
    except:
        return None

# Normalize names
def _key(v):
    return "".join(c for c in str(v).lower() if c.isalnum())

# Load specifications
def _specs(db):
    rows = system.db.runPrepQuery("SELECT ParameterName, REF, USL, LSL FROM StripCasting_ProcessSpecification", [], db)
    return dict((_key(r["ParameterName"]), (_num(r["LSL"]), _num(r["REF"]), _num(r["USL"]))) for r in rows)

# Configure BASE parameter tags and match specifications
def _parameters(db):
    params = [
        ("Pre Melt Pot Temp", "kpi_strip_premeltpot_temp", ["Pre Melt Pot Temperature", "Pre Melt Pot Temp"]),
        ("Feed Line Temp", "kpi_strip_feedline_temp", ["Feed Line Temperature", "Feed Line Temp"]),
        ("Casting Lead Pot", "kpi_strip_leadpot_temp", ["Casting Lead Pot Temperature", "Casting Lead Pot", "Lead Pot Temperature", "Lead Pot"]),
        ("Tundish Temp", "kpi_strip_tundish_temp", ["Tundish Temperature", "Tundish Temp"]),
        ("Lip Temp", "kpi_strip_lip_temp", ["Lip Temperature", "Lip Temp"]),
        ("Outlet Water Temp", "kpi_strip_outlet_water", ["Cooling Water Outlet Temperature", "Cooling Water Outlet Temp", "Outlet Water Temp"]),
        ("Drum Speed (Ref)", "kpi_strip_drum_speed", ["Drum Speed (Reference)", "Drum Speed (Ref)"]),
        ("Slitter Speed (Ref)", "kpi_strip_slitter_speed", ["Slitter Speed (Reference)", "Slitter Speed (Ref)"])
    ]
    specs, result = _specs(db), []
    for name, tag, aliases in params:
        spec = next((specs[_key(a)] for a in aliases if _key(a) in specs), None)
        if spec is None:
            for a in aliases:
                k = _key(a)
                spec = next((v for s, v in specs.items() if k and (k in s or s in k)), None)
                if spec:
                    break
        if spec and spec[0] is not None and spec[2] is not None:
            result.append((name, [BASE + tag], spec[0], spec[1], spec[2]))
    return result

# Find historian value column
def _valueColumn(ds):
    counts = [sum(1 for r in range(ds.getRowCount()) if ds.getValueAt(r, c) is not None) for c in range(1, ds.getColumnCount())]
    return counts.index(max(counts)) + 1 if counts and max(counts) else None

# Read out-of-limit historian records
def _scan(name, path, lsl, ref, usl, end, start, limit):
    found, seen, sliceEnd, days = [], set(), end, 1
    while True:
        sliceStart = start if start is not None else system.date.addDays(end, -days)
        try:
            ds = system.tag.queryTagHistory(paths=path, startDate=sliceStart, endDate=sliceEnd, returnSize=-1, returnFormat="Wide", includeBoundingValues=(start is not None))
        except:
            return found
        col = _valueColumn(ds) if ds and ds.getRowCount() else None
        if col is not None:
            for r in range(ds.getRowCount() - 1, -1, -1):
                ts, v = ds.getValueAt(r, 0), _num(ds.getValueAt(r, col))
                if ts is None or v is None or ts > end:
                    continue
                if start is not None and ts < start:
                    ts = start
                status = "Above" if v > usl else "Below" if v < lsl else "Within Limit"
                if status == "Within Limit" or ts.getTime() in seen:
                    continue
                seen.add(ts.getTime())
                sign = ">" if status == "Above" else "<"
                spec = u"%.3f \u00b1 %.3f" % (ref, usl - ref) if ref is not None and abs((usl - ref) - (ref - lsl)) < 0.000001 else u"%.3f\u2013%.3f" % (lsl, usl)
                event = "%.3f %s spec (%s)" % (v, sign, spec)
                found.append([ts, name, event, v, usl, lsl, 1, status])
                if len(found) >= limit:
                    return found
        if start is not None or days >= 365:
            return found
        sliceEnd, days = sliceStart, min(days * 4, 365)

# Collect latest alerts
def _collect(start, end, limit, db):
    rows = []
    for name, path, lsl, ref, usl in _parameters(db):
        rows.extend(_scan(name, path, lsl, ref, usl, end, start, limit))
    rows.sort(key=lambda r: r[0], reverse=True)
    return rows[:limit]

# Get top 60 alerts from current shift
def getShiftAlerts(db="localhost"):
    return system.dataset.toDataSet(["time", "parameter", "event", "value", "USL", "LSL", "isAbove", "Status"], _collect(_shiftStart(), system.date.now(), 60, db))

# Get latest 5 alerts
def getLatestFiveRecords(db="localhost"):
    return system.dataset.toDataSet(["time", "parameter", "event", "value", "USL", "LSL", "isAbove", "Status"], _collect(None, system.date.now(), 5, db))