"""One-time download of the JKP stock-level data from WRDS (requires a WRDS account).

    .venv\\Scripts\\python get_wrds_data.py      (from the project folder)

The script asks for your WRDS username and password (typed in your terminal,
never stored), and WRDS may send a Duo approval to your phone. It connects to
the WRDS PostgreSQL server directly with SQLAlchemy: the `wrds` package pins
pandas < 2.3, which would downgrade the project's pandas.

Why: the anomaly returns in the notebook are portfolio-level. To charge
costs on the NET stock trades (the "trading diversification" of DeMiguel,
Martín-Utrera, Nogales and Uppal, RFS 2020), the notebook rebuilds the stock
holdings of every anomaly portfolio from this file. That needs, for every
US stock and month: its characteristics, its market cap, its size group, its
next-month return and its bid-ask spread.

Source table: contrib.global_factor (Jensen-Kelly-Pedersen Global Factor Data),
US main observations only (the four screens recommended in the JKP WRDS guide).
Writes data/wrds/usa_YYYY.parquet, one file per year, so an interrupted
download resumes where it stopped. Run the notebook once before this script:
the characteristic names come from data/jkp_monthly.parquet.
"""
import getpass
from pathlib import Path

import pandas as pd
import sqlalchemy as sa

FIRST_YEAR, LAST_YEAR = 1986, 2025      # first portfolio is formed in December 1986
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "data" / "wrds"
IDS = ["id", "permno", "eom", "me", "size_grp", "ret_exc_lead1m", "source_crsp", "prc", "bidaskhl_21d"]
TEXT_COLUMNS = ["id", "permno", "eom", "size_grp"]


def characteristics() -> list:
    # The factor names of the JKP zoo, which are also the characteristic column names.
    path = ROOT / "data" / "jkp_monthly.parquet"
    if not path.exists():
        raise SystemExit("Run factor_zoo_strategy.ipynb once first (it downloads data/jkp_monthly.parquet).")
    return sorted(pd.read_parquet(path, columns=["name"])["name"].unique())


def query(columns: list, year: int) -> str:
    return (f"SELECT {', '.join(columns)} FROM contrib.global_factor "
            "WHERE excntry = 'USA' AND common = 1 AND exch_main = 1 AND primary_sec = 1 AND obs_main = 1 "
            f"AND eom BETWEEN '{year}-01-01' AND '{year}-12-31'")


def compact(df: pd.DataFrame) -> pd.DataFrame:
    # float32 halves the file size; precision is far beyond what the characteristics carry.
    numeric = df.columns.difference(TEXT_COLUMNS)
    df[numeric] = df[numeric].astype("float32")
    return df


class WRDS:
    """Minimal WRDS connection: same server, port and SSL settings as the official `wrds` package."""

    def __init__(self):
        url = sa.URL.create("postgresql+psycopg2", username=input("WRDS username: ").strip(),
                            password=getpass.getpass("WRDS password: "),
                            host="wrds-pgdata.wharton.upenn.edu", port=9737, database="wrds")
        self.engine = sa.create_engine(url, connect_args={"sslmode": "require"})

    def describe_table(self, library: str, table: str) -> pd.DataFrame:
        sql = ("SELECT column_name AS name FROM information_schema.columns "
               f"WHERE table_schema = '{library}' AND table_name = '{table}'")
        return self.raw_sql(sql)

    def raw_sql(self, sql: str, date_cols=None) -> pd.DataFrame:
        with self.engine.connect() as conn:
            return pd.read_sql(sa.text(sql), conn, parse_dates=date_cols)

    def close(self):
        self.engine.dispose()


def main(db=None) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    db = db or WRDS()
    available = set(db.describe_table("contrib", "global_factor")["name"])
    wanted = IDS + [c for c in characteristics() if c not in IDS]
    columns = [c for c in wanted if c in available]
    missing = [c for c in wanted if c not in available]
    print(f"{len(columns)} columns", f"(not in the table: {missing})" if missing else "")
    for year in range(FIRST_YEAR, LAST_YEAR + 1):
        path = OUT / f"usa_{year}.parquet"
        if path.exists():
            continue
        df = compact(db.raw_sql(query(columns, year), date_cols=["eom"]))
        df.to_parquet(path, index=False)
        print(f"{year}: {len(df):,} stock-months, {df['eom'].nunique()} months, "
              f"{path.stat().st_size / 1e6:.0f} MB", flush=True)
    db.close()
    print("done:", OUT)


if __name__ == "__main__":
    main()
