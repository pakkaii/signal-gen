import xlrd


def follow(fn):
    sh = xlrd.open_workbook(fn).sheet_by_name("italy_li"); head = sh.row_values(2); out = {}
    for c, h in enumerate(head):
        if "Actual" in str(h) and str(h)[:4].isdigit():
            for r in range(4, 16):
                v = sh.cell_value(r, c)
                if isinstance(v, float) and v: out[int(h[:4]), r - 3] = v
    return out
