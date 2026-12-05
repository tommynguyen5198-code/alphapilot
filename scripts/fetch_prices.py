"""Download daily prices from Tiingo, one Parquet file per ticker (resumable)."""

import argparse
import os
import sys
import time
from pathlib import Path

import pandas as pd
import requests

API_URL = "https://api.tiingo.com/tiingo/daily/{ticker}/prices"
MIN_INTERVAL_S = 75  # free plan allows 50 requests per hour -> stay under it


def fetch_one(session: requests.Session, ticker: str, start: str, token: str) -> pd.DataFrame:
    resp = session.get(
        API_URL.format(ticker=ticker),
        params={"startDate": start, "format": "json"},
        headers={"Authorization": f"Token {token}"},
        timeout=30,
    )
    if resp.status_code == 429:
        sys.exit("Rate limited (HTTP 429). Wait an hour and rerun: finished tickers are skipped.")
    resp.raise_for_status()

    df = pd.DataFrame(resp.json())
    if df.empty:
        raise ValueError(f"{ticker}: no rows returned")
    df["date"] = pd.to_datetime(df["date"].str[:10])  # "2015-01-02T00:00:00.000Z" -> date
    df.insert(0, "ticker", ticker)
    return df


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--universe", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--start", default="2015-01-01")
    args = parser.parse_args()

    token = os.environ.get("TIINGO_API_KEY")
    if not token:
        sys.exit("TIINGO_API_KEY is not set")

    tickers = pd.read_csv(args.universe)["ticker"].tolist()
    args.out.mkdir(parents=True, exist_ok=True)
    todo = [t for t in tickers if not (args.out / f"{t}.parquet").exists()]
    done = len(tickers) - len(todo)
    print(f"{len(tickers)} tickers, {done} already downloaded, {len(todo)} to go")

    with requests.Session() as session:
        for i, ticker in enumerate(todo, start=1):
            df = fetch_one(session, ticker, args.start, token)
            df.to_parquet(args.out / f"{ticker}.parquet", index=False)
            print(
                f"[{i}/{len(todo)}] {ticker}: {len(df)} rows "
                f"{df['date'].min():%Y-%m-%d} -> {df['date'].max():%Y-%m-%d}",
                flush=True,
            )
            if i < len(todo):
                time.sleep(MIN_INTERVAL_S)


if __name__ == "__main__":
    main()
