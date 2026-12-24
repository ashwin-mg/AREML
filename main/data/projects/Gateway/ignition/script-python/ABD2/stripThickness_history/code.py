
BASE = "[default]Edge Nodes/AREML/ABD2/P02/SEC01/SUBSEC01/SC/"
SHIFT_START = "[default]Shift/ShiftStartDate"

# Get shift start time
def _shiftStart():
    v = system.tag.readBlocking([SHIFT_START])[0].value
    if isinstance(v, basestring):
        v = system.date.parse(v.replace(u"\u202f", " ").replace(u"\xa0", " ").strip(), "MMM d, yyyy, h:mm:ss a")
    return v

# Load thickness specifications
def _loadSpec():
    rows = system.db.runNamedQuery("StripCasting/GetStripThickSpec", {})
    return dict((str(r["StripType"]).strip().upper(), (r["Thickness_REF"], r["Thickness_USL"], r["Thickness_LSL"])) for r in rows)

# Get thickness status
def _status(t, usl, lsl):
    if usl is None or lsl is None:
        return "No Spec"
    return "Above" if t > float(usl) else "Below" if t < float(lsl) else "Within Limit"

# Get latest 60 historical thickness records from shift start
def getHistory():
    paths = [BASE + n for n in ("kpi_strip_part_number", "kpi_strip_coiltype", "kpi_avg_strip_thickness")]
    hist = system.tag.queryTagHistory(paths, startDate=_shiftStart(), endDate=system.date.now(), returnSize=-1, returnFormat="Wide", includeBoundingValues=True)
    spec = _loadSpec()
    part, coil = None, None
    records = []

    for i in range(hist.getRowCount()):
        ts, p, c, t = [hist.getValueAt(i, k) for k in range(4)]
        part = p if p is not None else part
        coil = c if c is not None else coil

        if t is not None and coil not in (None, ""):
            ref, usl, lsl = spec.get(str(coil).strip().upper(), (None, None, None))
            t = round(float(t), 3)
            dev = round(t - float(ref), 3) if ref is not None else None
            devAbs = abs(dev) if dev is not None else None
            records.append([ts, part, coil, t, ref, usl, lsl, devAbs, dev, _status(t, usl, lsl)])

    records = records[-60:]
    records.reverse()
    data = [[n] + r for n, r in enumerate(records, 1)]

    return system.dataset.toDataSet(["SNo", "Time", "PartNumber", "CoilType", "Thickness", "REF", "USL", "LSL", "Deviation", "Dev", "Status"], data)

# Get last deviation for each coil
def getLastDeviation():
    hist = getHistory()
    last = {}

    for r in system.dataset.toPyDataSet(hist):
        key = (r["PartNumber"], r["CoilType"])
        if key not in last:
            last[key] = [r[c] for c in hist.getColumnNames()]

    return system.dataset.toDataSet(list(hist.getColumnNames()), list(last.values()))

# Get top 5 historical records
def getTop5():
    hist = getHistory()
    cols = list(hist.getColumnNames())
    rows = [[r[c] for c in cols] for r in system.dataset.toPyDataSet(hist)[:5]]
    return system.dataset.toDataSet(cols, rows)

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
    
    
    
    
    
    
    

def calculateCpk(weights, USL, LSL):
    """
    Calculates Cpk using the Moving Range method.

    weights : List of actual weight measurements
    USL     : Upper Specification Limit
    LSL     : Lower Specification Limit
    """

    if len(weights) < 2:
        raise Exception("At least 2 measurements are required.")

    if USL <= LSL:
        raise Exception("Invalid specification limits.")

    # Calculate Mean
    mean = sum(weights) / float(len(weights))

    # Calculate Moving Ranges
    movingRanges = []

    for i in range(1, len(weights)):
        MR = abs(weights[i] - weights[i - 1])
        movingRanges.append(MR)

    # Calculate Average Moving Range
    averageMR = sum(movingRanges) / float(len(movingRanges))

    # Calculate Sigma
    sigma = averageMR / 1.128

    if sigma <= 0:
        raise Exception("Sigma is zero. Cpk cannot be calculated.")

    # Calculate CPU and CPL
    CPU = (USL - mean) / (3.0 * sigma)
    CPL = (mean - LSL) / (3.0 * sigma)

    # Calculate Cpk
    Cpk = min(CPU, CPL)

    return {
        "Mean": mean,
        "AverageMR": averageMR,
        "Sigma": sigma,
        "CPU": CPU,
        "CPL": CPL,
        "Cpk": Cpk,
        "Count": len(weights)
    }


#====================================================
#Author:Nikhil
#CreateAt:2026-11-19
#Desc: To Calculate Strip weight cpk value
#====================================================

def calculateStripWeightCpk(data):
    """
    Groups strip weight records by strip type.
    Calculates individual Cpk for each type.
    Returns the lowest valid Cpk as cumulative shift Cpk.

    Expected dataset columns:
        StripType
        ActualWeightKg
        Weight_USL
        Weight_LSL
    """

    stripTypeData = {}

    # Group weights by strip type
    for row in data:

        stripType = row["StripType"]
        actualWeight = row["ActualWeightKg"]
        USL = row["Weight_USL"]
        LSL = row["Weight_LSL"]

        if stripType is None:
            raise Exception("Strip type is missing.")

        if actualWeight is None:
            continue

        if USL is None or LSL is None:
            raise Exception(
                "Specification missing for strip type: %s" % stripType
            )

        stripType = str(stripType).strip().upper()

        actualWeight = float(actualWeight)
        USL = float(USL)
        LSL = float(LSL)

        if stripType not in stripTypeData:
            stripTypeData[stripType] = {
                "USL": USL,
                "LSL": LSL,
                "Weights": []
            }

        else:
            if (stripTypeData[stripType]["USL"] != USL or
                    stripTypeData[stripType]["LSL"] != LSL):
                raise Exception(
                    "Inconsistent specification for: %s" % stripType
                )

        stripTypeData[stripType]["Weights"].append(actualWeight)

    if not stripTypeData:
        raise Exception("No valid strip weight records found.")

    # Calculate individual Cpk
    results = {}

    for stripType, details in stripTypeData.items():

        result = calculateCpk(
            details["Weights"],
            details["USL"],
            details["LSL"]
        )

        results[stripType] = result

    # Calculate cumulative shift Cpk
    cumulativeCpk = min(
        [result["Cpk"] for result in results.values()]
    )

    return {
        "CumulativeCpk": cumulativeCpk,
        "StripTypeResults": results
    }
 