"""Working days by quarter and country, from the public holiday rules (computed, nothing downloaded).
Countries without a rule here use plain Monday to Friday days."""
import datetime as dt
from functools import lru_cache
D = dt.date
W = dt.timedelta


def easter(y):
    a, b, c = y % 19, y // 100, y % 100
    d, e = divmod(b, 4)
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    m = (32 + 2 * e + 2 * i - h - k) % 7
    n = (a + 11 * h + 22 * m) // 451
    mo, da = divmod(h + m - 7 * n + 114, 31)
    return D(y, mo, da + 1)


def nth(y, m, wd, n):
    """n-th weekday wd (0 = Monday) of the month; n = -1 for the last."""
    if n > 0:
        d = D(y, m, 1)
        return d + W((wd - d.weekday()) % 7 + 7 * (n - 1))
    d = (D(y + (m == 12), m % 12 + 1, 1)) - W(1)
    return d - W((d.weekday() - wd) % 7)


def uk_sub(ds):
    out = set()
    for d in sorted(ds):
        while d.weekday() > 4 or d in out:
            d += W(1)
        out.add(d)
    return out


@lru_cache(None)
def holidays(c, y):
    e = easter(y)
    gf, em, asc, wm, cc = e - W(2), e + W(1), e + W(39), e + W(50), e + W(60)
    fx = lambda *md: {D(y, m, d) for m, d in md}
    if c == "SE":      # eves of Midsummer, Christmas and New Year count as days off
        mid = next(D(y, 6, d) for d in range(19, 26) if D(y, 6, d).weekday() == 4)
        return fx((1, 1), (1, 6), (5, 1), (6, 6), (12, 24), (12, 25), (12, 26), (12, 31)) | {gf, em, asc, mid}
    if c == "FI":
        mid = next(D(y, 6, d) for d in range(19, 26) if D(y, 6, d).weekday() == 4)
        return fx((1, 1), (1, 6), (5, 1), (12, 6), (12, 24), (12, 25), (12, 26)) | {gf, em, asc, mid}
    if c == "NO":
        return fx((1, 1), (5, 1), (5, 17), (12, 25), (12, 26)) | {e - W(3), gf, em, asc, wm}
    if c == "DK":
        s = fx((1, 1), (6, 5), (12, 24), (12, 25), (12, 26)) | {e - W(3), gf, em, asc, wm}
        return s | ({e + W(26)} if y <= 2023 else set())      # Great Prayer Day abolished from 2024
    if c == "DE":
        return fx((1, 1), (5, 1), (10, 3), (12, 25), (12, 26)) | {gf, em, asc, wm}
    if c == "NL":
        k = D(y, 4, 27) if D(y, 4, 27).weekday() != 6 else D(y, 4, 26)
        return fx((1, 1), (12, 25), (12, 26)) | {em, asc, wm, k}
    if c == "BE":
        return fx((1, 1), (5, 1), (7, 21), (8, 15), (11, 1), (11, 11), (12, 25)) | {em, asc, wm}
    if c == "FR":
        return fx((1, 1), (5, 1), (5, 8), (7, 14), (8, 15), (11, 1), (11, 11), (12, 25)) | {em, asc, wm}
    if c == "ES":
        return fx((1, 1), (1, 6), (5, 1), (8, 15), (10, 12), (11, 1), (12, 6), (12, 8), (12, 25)) | {gf}
    if c == "IT":
        return fx((1, 1), (1, 6), (4, 25), (5, 1), (6, 2), (8, 15), (11, 1), (12, 8), (12, 25), (12, 26)) | {em}
    if c == "CH":
        return fx((1, 1), (8, 1), (12, 25), (12, 26)) | {gf, em, asc, wm}
    if c == "AT":
        return fx((1, 1), (1, 6), (5, 1), (8, 15), (10, 26), (11, 1), (12, 8), (12, 25), (12, 26)) | {em, asc, wm, cc}
    if c == "PL":
        return fx((1, 1), (1, 6), (5, 1), (5, 3), (8, 15), (11, 1), (11, 11), (12, 25), (12, 26)) | {em, cc}
    if c == "UK":
        may = nth(y, 5, 0, 1) if y != 2020 else D(2020, 5, 8)
        spring = nth(y, 5, 0, -1) if y != 2022 else D(2022, 6, 2)
        s = {gf, em, may, spring, nth(y, 8, 0, -1)} | uk_sub(fx((1, 1))) | uk_sub(fx((12, 25), (12, 26)))
        return s | {2022: {D(2022, 6, 3), D(2022, 9, 19)}, 2023: {D(2023, 5, 8)}}.get(y, set())
    if c == "US":
        def ob(m, d):
            x = D(y, m, d)
            return x + W(1) if x.weekday() == 6 else x - W(1) if x.weekday() == 5 and m != 1 else x
        return {ob(1, 1), nth(y, 5, 0, -1), ob(7, 4), nth(y, 9, 0, 1), nth(y, 11, 3, 4), ob(12, 25)}
    return set()


def bounds(q):
    y, n = int(q[:4]), int(q[5])
    a = D(y, 3 * n - 2, 1)
    b = D(y + (n == 4), 3 * n % 12 + 1, 1) - W(1)
    return a, b


def back(q, n=1):
    k = int(q[:4]) * 4 + int(q[5]) - 1 - n
    return "%dQ%d" % (k // 4, k % 4 + 1)


@lru_cache(None)
def workdays(c, q):
    a, b = bounds(q)
    if c == "ALL":                  # service every day of the week
        return (b - a).days + 1
    h = holidays(c, a.year)
    return sum((a + W(i)).weekday() < 5 and (a + W(i)) not in h for i in range((b - a).days + 1))


if __name__ == "__main__":
    w = {"US": .19, "FR": .15, "NL": .14, "DE": .08, "BE": .07, "IT": .08, "ES": .07, "UK": .04, "JP": .18}
    print("rough Randstad-like mix, against its own printed table (Q3 2022 report, page 12)")
    pr = {2022: (63.2, 62.1, 64.8, 62.7), 2021: (62.4, 62.2, 65.1, 63.9), 2020: (63.6, 61.6, 65.1, 63.7)}
    for y in pr:
        print(y, [(round(sum(v * workdays(c, f"{y}Q{n}") for c, v in w.items()), 1), pr[y][n - 1]) for n in (1, 2, 3, 4)])
    print({y: easter(y).isoformat() for y in range(2014, 2027)})
    for c in ("SE", "UK", "US", "DE"):
        print(c, [workdays(c, f"{y}Q{n}") for y in (2016, 2024, 2026) for n in (1, 2, 3, 4)])
