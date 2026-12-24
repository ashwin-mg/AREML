from java.io import ByteArrayInputStream
from org.apache.poi.ss.usermodel import WorkbookFactory, CellType
import system
import json


def get_mold_and_cycletime(itemcode, line):
    query = 'select mold_id, cycle_time from itemcodetoline where line_id =? and item_code =?'
    ds = system.db.runPrepQuery(query, [line, itemcode], 'localhost')
    if ds:
        print itemcode, {'mold': ds.getValueAt(0, 0), 'cycletime': ds.getValueAt(0, 1)}
        return {'mold': ds.getValueAt(0, 0), 'cycletime': ds.getValueAt(0, 1)}
    print itemcode, {'mold': 0, 'cycletime': 0}
    return {'mold': 0, 'cycletime': 0}


def get_cell_value(cell):
    if cell is None:
        return None
    cell_type = cell.getCellType()
    if cell_type == CellType.NUMERIC:
        return cell.getNumericCellValue() or 0
    elif cell_type == CellType.STRING:
        return cell.getStringCellValue()
    elif cell_type == CellType.BOOLEAN:
        return cell.getBooleanCellValue()
    elif cell_type == CellType.BLANK:
        return None
    else:
        # fallback to string
        return str(cell)


def processExcelAndCalculateTimes(fileData=None, actionDate=None, userName=None, sheetNum=0):
    fileData = system.file.readFileAsBytes("C:\\Users\\anl1\\Desktop\\Schedule_latest.xlsx")
    byteStream = ByteArrayInputStream(fileData)
    wb = WorkbookFactory.create(byteStream)
    sheet = wb.getSheetAt(sheetNum)

    firstRow = sheet.getFirstRowNum()
    lastRow = sheet.getLastRowNum()
    headerRow = sheet.getRow(firstRow)
    firstCol = headerRow.getFirstCellNum()
    lastCol = headerRow.getLastCellNum()

    # Prepare rows in dictionary grouped by Line
    lines_dict = {}
    for i in range(firstRow + 1, lastRow + 1):
        row = sheet.getRow(i)
        if row is None:
            continue
        line_cell = row.getCell(0)
        type_cell = row.getCell(1)
        a_cell = row.getCell(4)
        b_cell = row.getCell(2)
        c_cell = row.getCell(3)

        line = int(get_cell_value(line_cell)) if get_cell_value(line_cell) else None
        dt_type = str(get_cell_value(type_cell)).strip().lower() if get_cell_value(type_cell) else ''
        a = get_cell_value(a_cell) or 0
        b = get_cell_value(b_cell) or 0
        c = get_cell_value(c_cell) or 0

        if line is None or dt_type == '':
            continue

        if line not in lines_dict:
            lines_dict[line] = []

        lines_dict[line].append({
            'type': dt_type,
            'A': float(a),
            'B': float(b),
            'C': float(c)
        })

    shifts = ['A', 'B', 'C']
    result = {}

    for line, entries in lines_dict.items():
        line_result = {}

        for shift in shifts:
            shift_result = {'jh': 0, 'corking': 0, 'handingover': 0, 'pm': 0, 'variantchange': 0, 'typechange': 0}
            total_minutes = 0
            prev_itemcode = None
            prev_mold = None

            for entry in entries:
                type_item = entry['type']
                col_val = entry[shift]

                qty = float(col_val or 0)

                if 'jh' in type_item:
                    shift_result['jh'] += qty
                elif 'cork' in type_item:
                    shift_result['corking'] += qty
                elif 'hand' in type_item:
                    shift_result['handingover'] += qty
                elif 'pm' in type_item:
                    shift_result['pm'] += qty
                elif type_item and (type_item[0].isdigit() or type_item.startswith('180')):
                    itemcode = entry['type']
                    mold_cyc = get_mold_and_cycletime(itemcode, line)
                    mold = mold_cyc['mold']
                    cycletime = mold_cyc['cycletime']

                    if qty > 0 and cycletime > 0:
                        prod_minutes = (cycletime * qty) / 60.0
                        total_minutes += prod_minutes

                        if prev_itemcode:
                            if itemcode != prev_itemcode:
                                if mold == prev_mold:
                                    shift_result['variantchange'] += 20
                                    total_minutes += 20
                                else:
                                    shift_result['typechange'] += 60
                                    total_minutes += 60

                        prev_itemcode = itemcode
                        prev_mold = mold

            # Add fixed activities time
            total_minutes += shift_result['jh'] + shift_result['corking'] + shift_result['handingover'] + shift_result['pm']
            total_minutes += shift_result['variantchange'] + shift_result['typechange']

            line_result[shift] = shift_result

        result[line] = line_result

    byteStream.close()
    return result


k = processExcelAndCalculateTimes()

# Optional: Uncomment to view formatted output
# for i in k:
#     val = json.dumps(k[i], indent=5)
#     print i, val
