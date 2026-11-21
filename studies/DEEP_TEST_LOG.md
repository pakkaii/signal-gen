# Deep-test log

One row per idea put through `DEEP_TEST_PROTOCOL.md`. Time is the agent's wall-clock time; tokens are the agent's own use and exclude the reviewer's checking.

| # | Date | Company | Deep verdict | Best forecaster and holdout | Versions | Time | Agent tokens | What it taught |
|---|---|---|---|---|---|---|---|---|
| 1 (pilot) | 2026-11-21 | PBF Energy (refining margin per barrel) | Build with caution: no edge under the four-part rule | The solo crack spread stays the forecaster to use (miss 2.39 against 4.17 dollars a barrel; holdout 2.26 against 4.35, 4 of 8 wins). The lasso model chosen before the holdout was 10% better before it (2.15) and 30% worse on it (2.93). | 20 forecasters, 40 runs | 20 min (Stages 2 to 4 only; solo test already done) | 146,000 | **More inputs did not help:** seven combinations and six model types all landed within noise of the solo signal. **The models leaned on a rival's earlier report** (Valero carried 60 to 85% of the weight), which cuts the lead from 28 days to 7, so forecasters must be named per lead length. **One of 20 models passed every numeric bar by luck;** only the pre-chosen model counts. **Tree models were the worst** with about 30 quarters of data. |
