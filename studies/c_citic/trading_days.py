"""Weekdays on which Shanghai and Shenzhen were shut (public holidays, typed from memory on 28 December 2026; 2016 on as in
the China Galaxy study). Check: open days per year must be 244, 243, 238, 245, 244, 244 for 2011 to 2016 and
244, 243, 244, 242, 242, 242, 243 for 2017 to 2019 and 2022 to 2025. Every day we do fetch carries the exchange's own date."""
import datetime as dt

SHUT = """
2011: 0103 0202-0208 0404 0405 0502 0606 0912 1003-1007
2012: 0102 0103 0123-0127 0402-0404 0430 0501 0622 1001-1005
2013: 0101-0103 0211-0215 0404 0405 0429-0501 0610-0612 0919 0920 1001-1007
2014: 0101 0131-0206 0407 0501 0502 0602 0908 1001-1007
2015: 0101 0102 0218-0224 0406 0501 0622 0903 0904 1001-1007
2016: 0101 0208-0212 0404 0502 0609 0610 0915 0916 1003-1007
2017: 0102 0127 0130-0202 0403 0404 0501 0529 0530 1002-1006
2018: 0101 0215 0216 0219-0221 0405 0406 0430 0501 0618 0924 1001-1005 1231
2019: 0101 0204-0208 0405 0501-0503 0607 0913 1001-1007
2022: 0103 0131-0204 0404 0405 0502-0504 0603 0912 1003-1007
2023: 0102 0123-0127 0405 0501-0503 0622 0623 0929 1002-1006
2024: 0101 0209-0216 0404 0405 0501-0503 0610 0916 0917 1001-1007
2025: 0101 0128-0204 0404 0501-0505 0602 1001-1008
2026: 0101 0102 0216-0223 0406 0501-0505 0619 0925
"""
CHECK = {2011: 244, 2012: 243, 2013: 238, 2014: 245, 2015: 244, 2016: 244, 2017: 244, 2018: 243, 2019: 244,
         2022: 242, 2023: 242, 2024: 242, 2025: 243}


def weekdays(a, b):
    while a <= b:
        if a.weekday() < 5:
            yield a
        a += dt.timedelta(1)


def shut_days():
    out = set()
    for line in SHUT.strip().splitlines():
        y, rest = line.split(":")
        for t in rest.split():
            p = [dt.date(int(y), int(x[:2]), int(x[2:])) for x in t.split("-")]
            out |= set(weekdays(p[0], p[-1]))
    return out


SHUTSET = shut_days()


def quarter_range(q):
    y, n = int(q[:4]), int(q[5])
    a = dt.date(y, 3 * n - 2, 1)
    b = dt.date(y + (n == 4), 1 if n == 4 else 3 * n + 1, 1) - dt.timedelta(1)
    return a, b


def open_days(q):
    return [d for d in weekdays(*quarter_range(q)) if d not in SHUTSET]


for _y, _n in CHECK.items():
    assert sum(len(open_days(f"{_y}Q{i}")) for i in (1, 2, 3, 4)) == _n, _y
