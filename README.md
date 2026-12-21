# Factor-zoo allocation with transaction costs

A market-neutral portfolio of the 145 US equity anomalies of the Jensen-Kelly-Pedersen factor zoo, with
transaction costs inside the optimizer and trades netted across anomalies at the stock level.
Out of sample from 1987 to 2025, using only anomalies already published at each date.

**Result:** net Sharpe ratio of 0.96 (95% confidence interval: 0.63 to 1.28), 10.0% a year at 10.4% volatility,
maximum drawdown of 22.1%. The deflated Sharpe ratio is 0.97, counting the 42 variants run in the notebook.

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

- **Half of the in-sample Sharpe ratio disappears out of sample.** It falls from 2.06 to 1.04 before costs. The step
  from all anomalies to published ones only (1.73 to 1.04) removes look-ahead, but it also leaves fewer anomalies
  in the early years. The gap is large in 1987-1999 (2.83 against 1.24) and small in 2010-2025 (1.19 against 1.10).
- **Costs must be inside the optimizer.** This is the largest gain: the net Sharpe ratio goes from 0.41 to 0.80.
- **Netting adds to it.** It removes 41% of the dollars traded and takes the Sharpe ratio from 0.87 to 1.01.
- **Knowing about netting in the optimizer does not help.** The difference with the factor-level portfolio executed on
  the netted book (1.01) is not significant. The strategy was defined before the netting-aware optimizer was run,
  but factor-level results on the same period were already known. The definition is kept.
- **It diversifies the market.** The correlation is 0.04, and a 50/50 mix at equal risk has a Sharpe ratio of 1.06.
  The Sharpe ratio is higher than the market's (0.57), but not significantly at the 5% level (p-value 0.062).

## Limits

- **Cost level.** With the same weights, the net Sharpe ratio is 0.96 at 10 bps, 0.74 at 20 and 0.53 at 30. It is 0.75
  with 30 bps before May 2001 and 10 after, 0.90 with 50 bps on microcaps, and 0.91 or 0.79 with a borrow fee of 25 or
  100 bps a year on the short side. The return is zero at about 55 bps.
- **Leverage cap.** The cap of 5 binds in 99% of the months, so the result depends on it. Other caps were tested only
  at the factor level, where 5 was the best value.
- **Shrinkage.** The penalty is chosen every December and is unstable: it is at an edge of its grid in 21 years out of
  39. The strategy does not beat the same portfolio without shrinkage (1.01).
- **Number of trials.** Earlier exploratory versions of the project are not in the 42 variants. With 100 trials, the
  deflated Sharpe ratio would be 0.89.
- **Capacity.** With market impact, the Sharpe ratio is 0.68 for a $100 million fund and 0.10 for $1 billion.

## Run it

```
python -m venv .venv
.venv\Scripts\activate            # Linux or macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m jupyter lab
```

1. Run sections 1 to 5 of the notebook. The anomaly and factor data download by themselves on the first run.
2. Run `python get_wrds_data.py` for the stock data (WRDS account required, about 1.4 GB). Section 6 needs it.
3. Run the rest. Section 9 needs the LaTeX folder of the report, which is not in this repository. It can be skipped.

The backtests take about 4 minutes at the factor level and 1 h 40 at the stock level. They are saved in `output/` and
read from there on the next runs. Set `RECOMPUTE = True` to run them again.

## Data

- Anomalies: Jensen, Kelly and Pedersen (2023), [jkpfactors.com](https://jkpfactors.com), licence CC BY-NC 4.0.
  Downloaded by the notebook, not redistributed here.
- Stocks: JKP Global Factor Data on WRDS, US common stocks, 1986-2025.
- Market and style factors: Kenneth French's data library.
- The results use data downloaded in December 2026. The sources revise their files, so numbers can move a little.

## References

- DeMiguel, Martín-Utrera, Nogales and Uppal (2020), A transaction-cost perspective on the multitude of firm
  characteristics, *Review of Financial Studies*.
- Kozak, Nagel and Santosh (2020), Shrinking the cross-section, *Journal of Financial Economics*.
- Jensen, Kelly and Pedersen (2023), Is there a replication crisis in finance?, *Journal of Finance*.
- Gârleanu and Pedersen (2013), Dynamic trading with predictable returns and transaction costs, *Journal of Finance*.
- Bailey and López de Prado (2014), The deflated Sharpe ratio, *Journal of Portfolio Management*.
