# Factor-zoo allocation with transaction costs

A market-neutral portfolio of the 145 US equity anomalies of the Jensen-Kelly-Pedersen factor zoo, with
transaction costs inside the optimizer and trades netted across anomalies at the stock level.
Out of sample from 1987 to 2025, using only anomalies already published at each date.

**Result:** net Sharpe ratio of 0.96, 10.0% a year at 10% volatility, maximum drawdown of 18.5%,
deflated Sharpe ratio of 0.97 after counting the 42 variants tested.

| File | Content |
|---|---|
| [`factor_zoo_strategy.pdf`](factor_zoo_strategy.pdf) | The report: method, equations, results, robustness and limits |
| [`factor_zoo_strategy.ipynb`](factor_zoo_strategy.ipynb) | The code: one notebook, from the data download to every table and figure |
| [`get_wrds_data.py`](get_wrds_data.py) | Downloads the stock-level data from WRDS (account required) |
| [`requirements.txt`](requirements.txt) | Python packages |

## The strategy

Every month, on the anomalies published before the current year:

1. **Expected returns.** Historical means of the market-neutral anomaly returns, shrunk towards zero in the
   principal-component basis (Kozak, Nagel and Santosh, 2020). Components with little variance, where a high
   Sharpe ratio is most likely noise, are shrunk the most.
2. **Risk.** A statistical model with 10 principal components plus a specific risk for each anomaly.
3. **Portfolio.** The weights that maximize the expected return net of trading costs, with a 10% volatility
   target, a zero market beta and a leverage cap of 5:

$$\max_w \; \mu^\top w \;-\; c\,\lVert (X - D)\,w \rVert_1 \;-\; \kappa\, c\,\lVert X\,(w - w_{t-1}) \rVert_1$$

$X$ holds the stocks of one unit of each anomaly and $D$ what is left of last month's holdings after returns,
so costs are charged on the net stock trades of the whole book: when one anomaly buys a stock that another
sells, only the difference is traded. $c$ = 10 bps per dollar traded, and $\kappa$ = 1/12 spreads the cost of a
trade over a 12-month holding period.

## From backtest to reality

Each line removes one favourable assumption (DeMiguel, Martín-Utrera, Nogales and Uppal, 2020).

| Step | Net Sharpe | Return (% a year) | Costs (% a year) |
|---|---:|---:|---:|
| 1. In sample, no costs | 2.06 | 24.1 | 0.0 |
| 2. Out of sample, all anomalies, no costs | 1.73 | 19.6 | 0.0 |
| 3. Published anomalies only, no costs | 1.04 | 11.6 | 0.0 |
| 4. With costs, optimizer ignores them | 0.41 | 4.5 | 7.1 |
| 5. Costs inside the optimizer | 0.80 | 8.0 | 4.0 |
| 6. Costs measured on each anomaly's stocks | 0.87 | 8.7 | 3.4 |
| 7. Trades netted across anomalies | 1.01 | 10.1 | 2.0 |
| **8. Optimizer aware of netting (the strategy)** | **0.96** | **10.0** | **2.2** |

## Key findings

- **Most of the in-sample Sharpe ratio is look-ahead**: estimating on the test period and trading anomalies
  before they were published.
- **Costs must be inside the optimizer**: it doubles the net Sharpe ratio compared with ignoring them.
- **Netting is the largest gain in the implementation**: it removes 41% of the dollars traded and adds 0.14 to
  the Sharpe ratio.
- **Knowing about netting in the optimizer does not help**: the difference with executing the factor-level
  portfolio on the netted book (1.01) is not significant. The strategy, fixed before the test, is kept.
- **It diversifies the market**: the correlation with the market is 0.04, and a 50/50 mix at equal risk has a
  Sharpe ratio of 1.06, against 0.96 for the strategy and 0.57 for the market.
- **Capacity is the main limit**: with market impact, the Sharpe ratio falls quickly above a few hundred
  million dollars.

## Data

- Anomalies: Jensen, Kelly and Pedersen (2023), [jkpfactors.com](https://jkpfactors.com), licence CC BY-NC 4.0.
  Downloaded by the notebook, not redistributed here.
- Stocks: JKP Global Factor Data on WRDS, US common stocks, 1986-2025.
- Market and style factors: Kenneth French's data library.

## References

- DeMiguel, Martín-Utrera, Nogales and Uppal (2020), A transaction-cost perspective on the multitude of firm
  characteristics, *Review of Financial Studies*.
- Kozak, Nagel and Santosh (2020), Shrinking the cross-section, *Journal of Financial Economics*.
- Jensen, Kelly and Pedersen (2023), Is there a replication crisis in finance?, *Journal of Finance*.
- Gârleanu and Pedersen (2013), Dynamic trading with predictable returns and transaction costs, *Journal of Finance*.
- Bailey and López de Prado (2014), The deflated Sharpe ratio, *Journal of Portfolio Management*.
