"""Raw CSV -> parquet, all columns as text, nothing changed."""
import pandas as pd
from config import RAW, BRONZE

def main():
    for f in ("speed_humps", "crashes_injury", "lpi_signals"):
        df = pd.read_csv(RAW / f"{f}.csv", dtype=str, keep_default_na=False, na_values=[""])
        df.to_parquet(BRONZE / f"{f}.parquet", compression="zstd")
        print(f"bronze {f}: {len(df):,} rows x {df.shape[1]}")

if __name__ == "__main__":
    main()
