"""Shared machinery for deep tests (see DEEP_TEST_PROTOCOL.md). Built from the PBF pilot.

Import from a study script:

    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
    import deep_helpers as dh

Everything works on plain pandas objects that share one row index. A row is one
company in one period, so the same code serves a single company (one row per
period) and a panel (several rows per period). `periods` is a Series of
period-end dates as "YYYY-MM-DD" strings on that index.

What is here
  SHOW_HOLDOUT            False when the script is run with --no-holdout
  split_holdout()         tested periods -> (before holdout, holdout)
  walk_forward()          fit on earlier periods only, forecast each tested period
  ols(), linear_models(), tree_models()   model factories with the protocol's fixed settings
  score()                 wins, average miss, direction, big-move quarters
  summarise()             one row per forecaster and era (and per company if asked)
  wide()                  compact printable table from summarise()
  frozen_choices()        prints the block of choices made before the holdout run
  not_covid()             mask of periods outside 2020 to 2023

Conventions
  y        what the model fits (usually the change in the figure)
  base     what is added back to the model output to get the forecast of the
           figure itself (last period's figure when y is a change; 0 when y is a level)
  naive    the harder simple forecast of the figure, fixed at Stage 1
  A "win" is a row where the forecast is closer to the actual figure than naive.
"""
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

HOLDOUT = 8                                   # last eight periods, scored once
COVID = ("2020", "2021", "2022", "2023")
SHOW_HOLDOUT = "--no-holdout" not in sys.argv


# ---------------------------------------------------------------- periods
def not_covid(periods):
    """True for rows whose period is outside 2020 to 2023."""
    return ~periods.str[:4].isin(COVID)


def split_holdout(test_periods, n=HOLDOUT):
    """Sorted unique tested periods -> (periods before the holdout, the last n)."""
    p = sorted(set(test_periods))
    return p[:-n], p[-n:]


# ---------------------------------------------------------------- models
class _OLS:
    """Plain least squares with an intercept."""

    def fit(self, X, y):
        A = np.column_stack([np.ones(len(X)), X])
        self.beta = np.linalg.lstsq(A, y, rcond=None)[0]
        self.coef_ = self.beta[1:]
        return self

    def predict(self, X):
        return self.beta[0] + np.asarray(X) @ self.beta[1:]


class _NoFit:
    """No fitting: the forecast change is the first input itself (slope 1)."""

    def fit(self, X, y):
        return self

    def predict(self, X):
        return np.asarray(X)[:, 0]


def ols():
    return _OLS()


def no_fit():
    return _NoFit()


def linear_models():
    """Ridge and lasso; the shrinkage strength is the only setting searched, inside
    each training window (inputs are standardised first)."""
    from sklearn.linear_model import LassoCV, RidgeCV
    from sklearn.model_selection import KFold
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return {
        "ridge": lambda: make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-2, 3, 20))),
        "lasso": lambda: make_pipeline(StandardScaler(), LassoCV(cv=KFold(5), alphas=30, max_iter=20000)),
    }


def tree_models():
    """Tree models with the protocol's fixed settings (nothing searched). Panels only."""
    from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
    from sklearn.tree import DecisionTreeRegressor
    return {
        "tree": lambda: DecisionTreeRegressor(max_depth=2, random_state=0),
        "forest": lambda: RandomForestRegressor(n_estimators=200, max_depth=3, random_state=0),
        "boost": lambda: GradientBoostingRegressor(n_estimators=50, max_depth=2, learning_rate=0.05, random_state=0),
    }


def importance(model, names):
    """Share of the fitted model's weight on each input (absolute coefficients for
    linear models on standardised inputs, split importance for trees)."""
    est = model.steps[-1][1] if hasattr(model, "steps") else model
    imp = np.abs(est.coef_) if hasattr(est, "coef_") else getattr(est, "feature_importances_", None)
    if imp is None:
        return {}
    tot = imp.sum()
    return dict(zip(names, (imp / tot if tot > 0 else imp).round(3)))


# ---------------------------------------------------------------- walk-forward
def walk_forward(y, X, base, periods, test_periods, make_model, train_mask=None,
                 min_train_periods=12, fallback=None, keep_importance=None, X_pred=None):
    """Forecast every row in each tested period with a model fitted only on rows
    from earlier periods (expanding window, by date, so in a panel no company's
    future reaches another's past).

    y, base     Series on the row index
    X           DataFrame of inputs on the row index (one column is fine)
    periods     Series of period-end strings on the row index
    make_model  function returning a fresh model with fit/predict
    train_mask  optional boolean Series: rows allowed in training (e.g. not_covid)
    min_train_periods  a period is forecast only if at least this many earlier
                periods have usable training rows
    fallback    optional Series of forecasts used where a row's inputs are missing
                or there is too little training data
    keep_importance  optional list; (period, {input: share}) is appended per fit
    X_pred      optional DataFrame with the same columns as X: the inputs to forecast
                from (for example the inputs as they stood 14 days before the release),
                while the model is still fitted on X from earlier periods

    Returns a Series of forecasts of the figure (base + model output).
    """
    X = X.to_frame() if isinstance(X, pd.Series) else X
    ok = y.notna() & X.notna().all(axis=1) & base.notna()
    if train_mask is not None:
        trainable = ok & train_mask
    else:
        trainable = ok
    out = pd.Series(np.nan, index=y.index)
    XP = X if X_pred is None else (X_pred.to_frame() if isinstance(X_pred, pd.Series) else X_pred)[list(X.columns)]
    for t in sorted(set(test_periods)):
        tr = trainable & (periods < t)
        te = (periods == t) & XP.notna().all(axis=1) & base.notna()
        if te.sum() == 0 or periods[tr].nunique() < min_train_periods:
            continue
        m = make_model().fit(X[tr].values, y[tr].values)
        out[te] = base[te].values + m.predict(XP[te].values)
        if keep_importance is not None:
            keep_importance.append((t, importance(m, list(X.columns))))
    if fallback is not None:
        in_test = periods.isin(set(test_periods))
        out = out.where(out.notna() | ~in_test, fallback)
    return out


# ---------------------------------------------------------------- scoring
def score(f, actual, naive, rows):
    """Score forecast f on the boolean row mask `rows` (rows without a forecast are skipped).

    wins / win_share   rows where f is closer to the actual than the simple forecast
    avg_miss           average absolute error of f; avg_miss_simple the same for naive
    direction          share of rows where f is on the same side of the simple
                       forecast as the actual turned out to be
    big_*              the same on the top third of rows by size of the actual move
                       away from the simple forecast (where a forecast pays)
    """
    r = rows & f.notna() & actual.notna() & naive.notna()
    n = int(r.sum())
    if n == 0:
        return None
    ef, en = (f[r] - actual[r]).abs(), (naive[r] - actual[r]).abs()
    move = (actual[r] - naive[r])
    call = (f[r] - naive[r])
    right = np.sign(move) == np.sign(call)
    big = move.abs() >= move.abs().quantile(2 / 3)
    return {"n": n, "wins": int((ef < en).sum()), "win_share": round(float((ef < en).mean()), 2),
            "avg_miss": round(float(ef.mean()), 2), "avg_miss_simple": round(float(en.mean()), 2),
            "direction": round(float(right.mean()), 2),
            "big_n": int(big.sum()), "big_wins": int((ef < en)[big].sum()),
            "big_miss": round(float(ef[big].mean()), 2), "big_miss_simple": round(float(en[big].mean()), 2),
            "big_direction": round(float(right[big].mean()), 2)}


def summarise(forecasts, actual, naive, eras, groups=None):
    """Long table: one row per forecaster, era and group.

    forecasts  {name: Series}
    eras       {era name: boolean row mask}
    groups     optional Series (e.g. company) on the row index; "ALL" is always included
    """
    rows = []
    gvals = [("ALL", pd.Series(True, index=actual.index))]
    if groups is not None:
        gvals += [(g, groups == g) for g in sorted(groups.unique())]
    for name, f in forecasts.items():
        for era, em in eras.items():
            for g, gm in gvals:
                s = score(f, actual, naive, em & gm)
                if s:
                    rows.append({"forecaster": name, "era": era, "group": g, **s})
    return pd.DataFrame(rows)


def wide(summary, group="ALL", eras=None, cols=("wins", "n", "avg_miss", "direction")):
    """Printable table: forecasters down, eras across, each cell 'wins/n miss dir'."""
    s = summary[summary["group"] == group]
    eras = eras or list(dict.fromkeys(s["era"]))
    names = list(dict.fromkeys(s["forecaster"]))
    out = pd.DataFrame(index=names, columns=eras, dtype=object)
    for _, r in s.iterrows():
        if r["era"] in eras:
            out.loc[r["forecaster"], r["era"]] = (f"{r['wins']}/{r['n']} {r['avg_miss']:.2f} "
                                                  f"d{r['direction']:.2f}")
    return out.fillna("")


def harder_naive(actual, candidates, rows):
    """Pick the simple forecast with the smaller average miss on `rows`.
    candidates: {name: Series}. Returns (name, Series, {name: miss})."""
    miss = {k: float((v[rows] - actual[rows]).abs().mean()) for k, v in candidates.items()}
    best = min(miss, key=miss.get)
    return best, candidates[best], miss


def frozen_choices(**choices):
    """Print the block of choices fixed before the single run that scores the holdout."""
    print("\n=== Frozen choices (made on periods before the holdout) ===")
    for k, v in choices.items():
        print(f"  {k}: {v}")
    print("  holdout shown in this run:", SHOW_HOLDOUT)
    print("===")
