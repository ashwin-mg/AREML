from collections import OrderedDict
database = ABD2.KPI.Get.g_traceability
#def getAssemblyData(startDate, endDate):
#    ds = system.db.execQuery(
#        "ABD2/Report/GetAssemblyData",
#        {
#            "database":database,
#            "startDate": startDate,
#            "endDate": endDate
#        }
#    )
#    return system.dataset.toPyDataSet(ds)
def getAssemblyData(startDate, endDate):

    ds = system.db.execQuery(
        "ABD2/Report/GetAssemblyData",
        {
            "database": database,
            "startDate": startDate,
            "endDate": endDate
        }
    )

    assemblyData = []

    if ds is None or ds.getRowCount() == 0:
        return assemblyData

    # Convert Dataset to list of dictionaries
    # without using system.dataset.toPyDataSet()
    columnCount = ds.getColumnCount()

    columnNames = []

    for col in range(columnCount):
        columnNames.append(
            ds.getColumnName(col)
        )

    for rowIndex in range(ds.getRowCount()):

        row = {}

        for colIndex in range(columnCount):
            row[columnNames[colIndex]] = ds.getValueAt(
                rowIndex,
                colIndex
            )

        assemblyData.append(row)

    return assemblyData


def getItemMapping(assemblyData):

    partNumbers = sorted(set(
        "'" + str(row["Battery_Part_No"]).replace("'", "''") + "'"
        for row in assemblyData
        if row["Battery_Part_No"]
    ))

    if len(partNumbers) == 0:
        return {}

    ds = system.db.execQuery(
        "ABD2/Report/GetItemCodeMapping",
        {
            "partNumbers": ",".join(partNumbers)
        }
    )

    mapping = {}

    # No system.dataset.toPyDataSet()
    if ds is None or ds.getRowCount() == 0:
        return mapping

    for i in range(ds.getRowCount()):

        itemCode = ds.getValueAt(i, "item_code")
        moldID = ds.getValueAt(i, "Mold_ID")
        sector = ds.getValueAt(i, "Sector")

        mapping[itemCode] = {
            "Mold_ID": moldID if moldID else "No Record",
            "Sector": sector
        }

    return mapping


def joinData(assemblyData, itemMap):

    batteryData = []

    for row in assemblyData:

        mapRow = itemMap.get(row["Battery_Part_No"], {})

        batteryData.append({
            "Assembly_Line_Number": row["Assembly_Line_Number"],
            "Created_Date": row["Created_Date"],
            "Mold_ID": mapRow.get("Mold_ID", "No Record"),
            "Sector": mapRow.get("Sector")
        })

    return batteryData


def generateReport(batteryData):

    lines = [
        "Line 01",
        "Line 02",
        "Line 03",
        "Line 04",
        "Line 05",
        "Line 06",
        "Line 07",
        "Line 08"
    ]

    result = OrderedDict()

    for line in lines:
        result[line] = {
            "molds": OrderedDict(),
            "sectors": set(),
            "changeCounts": {},
            "previousMold": None
        }

    for row in batteryData:

        line = row["Assembly_Line_Number"]
        mold = row["Mold_ID"]
        sector = row["Sector"]

        current = result[line]

        current["molds"][mold] = True

        if sector:
            current["sectors"].add(sector)

        previous = current["previousMold"]

        if previous is not None and previous != mold:
            current["changeCounts"][mold] = current["changeCounts"].get(mold, 0) + 1

        current["previousMold"] = mold

    headers = [
        "Line",
        "Mold",
        "Sectors",
        "Mold Count",
        "Change Over Count"
    ]

    rows = []

    for line in lines:

        current = result[line]

        moldList = []
        totalChanges = 0

        for mold in current["molds"]:

            count = current["changeCounts"].get(mold, 0)

            totalChanges += count

            if count == 0:
                moldList.append(mold)
            else:
                moldList.append("%s(%d)" % (mold, count))

        rows.append([
            line,
            ", ".join(moldList) if moldList else "-",
            ", ".join(sorted(current["sectors"])) if current["sectors"] else "-",
            len(current["molds"]),
            totalChanges
        ])

    return system.dataset.toDataSet(headers, rows)

#
#def getMoldChangeoverReport(startDate, endDate):
#
#    assemblyData = getAssemblyData(startDate, endDate)
#
#    itemMap = getItemMapping(assemblyData)
#
#    batteryData = joinData(assemblyData, itemMap)
#
#    return generateReport(batteryData)
def getMoldChangeoverReport(startDate, endDate):

    assemblyData = getAssemblyData(
        startDate,
        endDate
    )

    itemMap = getItemMapping(
        assemblyData
    )

    batteryData = joinData(
        assemblyData,
        itemMap
    )

    return generateReport(
        batteryData
    )