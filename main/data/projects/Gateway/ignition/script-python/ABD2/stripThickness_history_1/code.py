
BASE = "[default]Edge Nodes/AREML/ABD2/P02/SEC01/SUBSEC01/SC/"

# Get shift start time
def _shiftStart():
    v = system.tag.readBlocking([BASE + "ShiftStart"])[0].value
    if isinstance(v, basestring):
        v = system.date.parse(v.replace(u"\u202f", " ").replace(u"\xa0", " ").strip(), "MMM d, yyyy, h:mm:ss a")
    return v

# Load thickness specifications
def _loadSpec(db="localhost"):
    rows = system.db.runNamedQuery("StripCasting/GetStripThickSpec", {})
    return dict((str(r["StripType"]).strip().upper(), (r["Thickness_REF"], r["Thickness_USL"], r["Thickness_LSL"])) for r in rows)

# Get status based on thickness limits
def _status(t, usl, lsl):
    if usl is None or lsl is None:
        return "No Spec"
    return "Above" if t > float(usl) else "Below" if t < float(lsl) else "Within Limit"

# Get historical thickness records
def _history():
    paths = [BASE + n for n in ("kpi_strip_part_number", "kpi_strip_coiltype", "kpi_avg_strip_thickness")]
    start = _shiftStart()
    hist = system.tag.queryTagHistory(paths, startDate=start, endDate=system.date.now(), returnSize=-1, returnFormat="Wide", includeBoundingValues=True)
    return paths, hist

# Get last deviation for each coil
def getLastDeviationPerCoil(db="localhost", limit=100):
    paths, hist = _history()
    spec = _loadSpec(db)
    live = system.tag.readBlocking(paths[:2])
    part, coil = live[0].value, live[1].value
    records = []

    for i in range(hist.getRowCount()):
        ts, p, c, t = [hist.getValueAt(i, k) for k in range(4)]
        part = p if p is not None else part
        coil = c if c is not None else coil
        if t is not None and coil not in (None, ""):
            records.append((ts, part, coil, t))

    last = {}
    for ts, part, coil, t in records[-limit:]:
        last[(part, coil)] = (ts, t)

    data = []
    for n, ((part, coil), (ts, t)) in enumerate(sorted(last.items(), key=lambda x: x[1][0], reverse=True), 1):
        ref, usl, lsl = spec.get(str(coil).strip().upper(), (None, None, None))
        t = round(float(t), 3)
        data.append([n, ts, part, coil, t, ref, usl, lsl, round(t - float(ref), 3) if ref is not None else None, _status(t, usl, lsl)])

    return system.dataset.toDataSet(["SNo", "Time", "PartNumber", "CoilType", "Thickness", "REF", "USL", "LSL", "Deviation", "Status"], data)

# Get latest thickness data for each coil
def getData(db="localhost"):
    paths, hist = _history()
    spec = _loadSpec(db)
    live = system.tag.readBlocking(paths)
    part, coil = live[0].value, live[1].value
    latest = {}

    for i in range(hist.getRowCount()):
        ts, p, c, t = [hist.getValueAt(i, k) for k in range(4)]
        part = p if p is not None else part
        coil = c if c is not None else coil
        if t is not None and coil not in (None, ""):
            latest[(part, coil)] = (ts, t)

    if live[1].value not in (None, "") and live[2].value is not None:
        latest[(live[0].value, live[1].value)] = (system.date.now(), live[2].value)

    data = []
    for n, ((part, coil), (ts, t)) in enumerate(sorted(latest.items(), key=lambda x: x[1][0], reverse=True), 1):
        ref, usl, lsl = spec.get(str(coil).strip().upper(), (None, None, None))
        t = round(float(t), 3)
        data.append([n, part, coil, t, round(t - float(ref), 3) if ref is not None else None, _status(t, usl, lsl)])

    return system.dataset.toDataSet(["SNo", "PartNumber", "CoilType", "Thickness", "Deviation", "Status"], data)

# Apply deviation colors
def applyColor(value):
    if not hasattr(value, "getColumnNames"):
        return value
    rows = []
    for r in system.dataset.toPyDataSet(value):
        row = dict((c, r[c]) for c in value.getColumnNames())
        dev = row["Deviation"]
        row["Deviation"] = {"value": "" if dev is None else dev, "style": {"color": "#FF0000" if row["Status"] in ("Above", "Below") else "#FFFFFF"}}
        rows.append(row)
    return rows