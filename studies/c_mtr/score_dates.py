"""Forecast dates (same rule as score.py)."""
import datetime as dt
def fdate(h): y, k = int(h[:4]), int(h[5]); return dt.date(y, 7, 31) if k == 1 else dt.date(y + 1, 2, 20)
