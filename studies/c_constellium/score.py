"""Scores the frozen forecast of Constellium's metal price lag. Rules: frozen_choices.json.
Inputs: figures.csv, company.csv, us_share.csv, duty.csv, prices.csv. Plus = lag raised profit."""
import csv
import datetime as dt
import statistics as st
import sys

sys.stdout.reconfigure(encoding="utf-8")


def rows(f):
    return list(csv.DictReader(open(f, encoding="utf-8")))


def q_add(q, k):
    n = int(q[:4]) * 4 + int(q[5]) - 1 + k
    return f"{n // 4}Q{n % 4 + 1}"


def months(q):
    y, k = int(q[:4]), int(q[5])
    return [f"{y}-{m:02d}" for m in range(3 * k - 2, 3 * k + 1)]


def end(q):
    y, k = int(q[:4]), int(q[5])
    return (dt.date(y + (k == 4), k * 3 % 12 + 1, 1) - dt.timedelta(1))


FIG = {r["period"]: r for r in rows("figures.csv")}
CO = {r["period"]: r for r in rows("company.csv")}
US = [(dt.date.fromisoformat(r["printed"]), float(r["us_share"])) for r in rows("us_share.csv")]
DUTY = [(dt.date.fromisoformat(r["start"]), float(r["rate"])) for r in rows("duty.csv")]
PR = {r["month"]: (float(r["lme_usd"]), float(r["usd_per_eur"])) for r in rows("prices.csv")}
MONTHS = sorted(PR)


def duty(m):
    d = dt.date.fromisoformat(m + "-01")
    v, n = 0.0, 0
    while d.strftime("%Y-%m") == m:
        v += [r for s, r in DUTY if s <= d][-1]
        n += 1
        d += dt.timedelta(1)
    return v / n


DUT = {m: duty(m) for m in MONTHS}


def fx(q):
    return st.mean(PR[m][1] for m in months(q))


def cur(q):
    return "USD" if q >= "2024Q4" else "EUR"


def actual(q, c=None):
    """first print, turned into currency c at the quarter's own average rate"""
    if q not in FIG or FIG[q]["lag"] == "":
        return None
    v, u = float(FIG[q]["lag"]), FIG[q]["unit"]
    c = c or u
    return v if c == u else v * fx(q) if c == "USD" else v / fx(q)


def stock_months(q):
    """latest balance sheet at or before quarter q"""
    p = q
    while p not in CO or CO[p]["inventories"] == "":
        p = q_add(p, -1)
        if p < "2012Q4":
            return None
    r = CO[p]
    return float(r["inventories"]) / (float(r["cost_for_stock"]) / float(r["cost_months"]))


def main(q, use_duty=True, shift=0):
    last = q_add(q, -1)
    if last not in CO or CO[last]["shipments_kt"] == "":
        return None
    t = float(CO[last]["shipments_kt"]) / 3          # thousand tonnes a month
    n = stock_months(last)
    if n is None:                                     # 2013: no balance sheet for the quarter before
        return None
    fday = end(q) + dt.timedelta(7)
    u = ([s for d, s in US if d <= fday] or [US[0][1]])[-1]
    out, c_us, c_eu = 0.0, None, None
    for i, m in enumerate(MONTHS):
        if m > months(q)[-1]:
            break
        if i < shift:
            continue
        src = MONTHS[i - shift]
        p_us = PR[src][0] * (1 + (DUT[src] if use_duty else 0))
        p_eu = PR[src][0] / PR[src][1]
        c_us = p_us if c_us is None else (n * c_us + p_us) / (n + 1)
        c_eu = p_eu if c_eu is None else (n * c_eu + p_eu) / (n + 1)
        if m in months(q):
            a, b = t * u * (p_us - c_us) / 1000, t * (1 - u) * (p_eu - c_eu) / 1000
            out += a + b * PR[m][1] if cur(q) == "USD" else a / PR[m][1] + b
    return out


def price_q(q, c, d=False):
    return st.mean(PR[m][0] * (1 + (DUT[m] if d else 0)) / (1 if c == "USD" else PR[m][1]) for m in months(q))


def dprice(q, c, d=False):
    last = q_add(q, -1)
    if last not in CO or CO[last]["shipments_kt"] == "":
        return None
    return float(CO[last]["shipments_kt"]) * (price_q(q, c, d) - price_q(last, c, d)) / 1000


def fit0(pairs, least):
    pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
    return sum(x * y for x, y in pairs) / sum(x * x for x, _ in pairs) if len(pairs) >= least else None


def forecasts(q):
    c = cur(q)
    past = [p for p in sorted(FIG) if p < q]
    l1, l2, l3, y = (actual(q_add(q, -k), c) for k in (1, 2, 3, 4))
    f = {"main": main(q), "S1 no duty": main(q, use_duty=False), "S2 month older": main(q, shift=1)}

    def m_in(p):                       # main forecast of an earlier quarter in currency c
        v = main(p)
        return None if v is None else v if cur(p) == c else v * fx(p)
    k = fit0([(m_in(p), actual(p, c)) for p in past], 8)
    f["S3 scaled"] = None if k is None else k * f["main"]
    f["zero"], f["last quarter"], f["year ago"] = 0.0, l1, y
    f["last + change"] = None if None in (l1, l2) else 2 * l1 - l2
    f["last four"] = None if None in (l1, l2, l3, y) else (l1 + l2 + l3 + y) / 4
    for name, d in (("price slope", False), ("slope with duty", True)):
        b = fit0([(dprice(p, c, d), actual(p, c)) for p in past], 6)
        x = dprice(q, c, d)
        f[name] = None if None in (b, x) else b * x
    f["plain price change"] = dprice(q, c)
    return f, k


RIVALS = ["zero", "last quarter", "year ago", "last + change", "last four", "price slope"]


def summary(label, qs, F, scale, hard):
    if not qs:
        return
    print(f"\n{label}: {len(qs)} quarters")
    print(f"  {'':20s} {'miss (m)':>9s} {'share':>7s} {'main closer':>12s} {'sign right':>11s} {'direction':>10s}")
    for k in F[qs[0]]:
        use = [q for q in qs if F[q][k] is not None]
        if not use:
            continue
        e = [abs(F[q][k] - actual(q)) for q in use]
        w = sum(abs(F[q]["main"] - actual(q)) < abs(F[q][k] - actual(q)) for q in use)
        nz = [q for q in use if actual(q) != 0]
        s = sum(F[q][k] * actual(q) > 0 for q in nz)
        dq = [q for q in use if F[q]["last quarter"] is not None and actual(q) != F[q]["last quarter"]]
        d = sum((F[q][k] - F[q]["last quarter"]) * (actual(q) - F[q]["last quarter"]) > 0 for q in dq)
        sh = st.mean(abs(F[q][k] - actual(q)) / scale[cur(q)] for q in use)
        note = "" if len(use) == len(qs) else f"  ({len(use)} only)"
        print(f"  {k:20s} {st.mean(e):9.1f} {sh:7.1%} {w:6d}/{len(use):<5d} {s:5d}/{len(nz):<5d} {d:4d}/{len(dq):<5d}{' <- hardest' if k == hard else ''}{note}")


if __name__ == "__main__":
    allq = [q for q in sorted(FIG) if q >= "2015Q1" and actual(q) is not None]
    F, K = {}, {}
    for q in allq:
        F[q], K[q] = forecasts(q)
    allq = [q for q in allq if F[q]["main"] is not None and all(F[q][r] is not None for r in RIVALS)]
    early = [q for q in allq if q < "2016Q4"]
    cnt = [q for q in allq if q >= "2016Q4" and FIG[q]["print"] == "first"]
    mid = [q for q in cnt if "2020Q1" <= q <= "2023Q4"]
    core = [q for q in cnt if q not in mid]
    scale = {c: st.mean(abs(actual(q)) for q in core if cur(q) == c) for c in ("EUR", "USD")}
    miss = {r: st.mean(abs(F[q][r] - actual(q)) for q in core) for r in RIVALS}
    hard = min(miss, key=miss.get)
    print("average absolute size of the line, counted quarters:", {c: round(v, 1) for c, v in scale.items()})
    print("\nquarter cur  stock  US    reported " + " ".join(f"{k[:10]:>10s}" for k in F[allq[0]]))
    for q in allq:
        fd = end(q) + dt.timedelta(7)
        lead = (dt.date.fromisoformat(FIG[q]["release_date"]) - fd).days if FIG[q]["release_date"] else ""
        print(f"{q} {cur(q)} {stock_months(q_add(q, -1)):6.2f} {([s for d, s in US if d <= fd] or [US[0][1]])[-1]:5.2f} {actual(q):9.0f} "
              + " ".join(f"{v:10.1f}" if v is not None else " " * 10 for v in F[q].values()) + f"  lead {lead}  k {K[q] or 0:.2f}")
    seen = {"2025Q1", "2025Q2", "2025Q3", "2026Q1", "2026Q2", "2026Q3"}
    summary("COUNTED, outside 2020 to 2023", core, F, scale, hard)
    summary("last 8 counted", core[-8:], F, scale, hard)
    summary("counted, without quarters seen before", [q for q in core if q not in seen], F, scale, hard)
    summary("2016Q4 to 2019Q4", [q for q in core if q < "2020"], F, scale, hard)
    summary("2024 on", [q for q in core if q >= "2024"], F, scale, hard)
    summary("2020 to 2023 (not counted)", mid, F, scale, hard)
    summary("all first prints, 2020 to 2023 included", cnt, F, scale, hard)
    summary("2015Q1 to 2016Q3 (not first prints, shown apart)", early, F, scale, hard)
    summary("counted plus 2015Q1 to 2016Q3", early + core, F, scale, hard)
    print("\nleave one quarter out (counted): main miss, hardest miss, wins")
    for q in core:
        r = [p for p in core if p != q]
        print(f"  {q}: {st.mean(abs(F[p]['main'] - actual(p)) for p in r):6.1f} {st.mean(abs(F[p][hard] - actual(p)) for p in r):6.1f} "
              f"{sum(abs(F[p]['main'] - actual(p)) < abs(F[p][hard] - actual(p)) for p in r)}/{len(r)}")
