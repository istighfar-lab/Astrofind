from pathlib import Path
from time import perf_counter

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_DATA_PATH = PROJECT_ROOT / "data" / "planets.csv"
PLANET_COLUMNS = [
    "pl_name",
    "hostname",
    "discoverymethod",
    "disc_year",
    "pl_orbper",
    "pl_orbsmax",
    "pl_rade",
    "pl_bmasse",
]
NUMERIC_COLUMNS = ["pl_orbper", "pl_orbsmax", "pl_rade", "pl_bmasse"]


def load_planets(
    csv_path: str | Path | None = None, return_sort_time: bool = False
) -> pd.DataFrame | tuple[pd.DataFrame, float]:
    """Load and prepare the NASA export for filtering and name searches."""
    source_path = Path(csv_path) if csv_path else DEFAULT_DATA_PATH
    raw = pd.read_csv(source_path, comment="#")

    missing_columns = [column for column in PLANET_COLUMNS if column not in raw]
    if missing_columns:
        raise ValueError(f"Kolom dataset tidak ditemukan: {missing_columns}")

    if "default_flag" in raw.columns:
        default_flag = pd.to_numeric(raw["default_flag"], errors="coerce")
        raw = raw.loc[default_flag.eq(1)].copy()

    planets = raw[PLANET_COLUMNS].copy()
    planets["pl_name"] = planets["pl_name"].astype("string").str.strip()
    planets = planets.dropna(subset=["pl_name"])
    planets = planets.loc[planets["pl_name"].ne("")].copy()
    planets["kunci"] = planets["pl_name"].str.casefold()

    for column in NUMERIC_COLUMNS:
        values = pd.to_numeric(planets[column], errors="coerce")
        invalid = planets[column].notna() & values.isna()
        if invalid.any():
            samples = planets.loc[invalid, column].astype(str).head(5).tolist()
            raise ValueError(f"Format angka tidak valid pada {column}: {samples}")
        planets[column] = values

    years = pd.to_numeric(planets["disc_year"], errors="coerce")
    invalid_years = planets["disc_year"].notna() & (
        years.isna() | years.mod(1).ne(0)
    )
    if invalid_years.any():
        raise ValueError("Kolom disc_year berisi tahun yang bukan bilangan bulat.")
    planets["disc_year"] = years.astype("Int64")

    duplicate_count = int(planets["kunci"].duplicated().sum())
    if duplicate_count:
        raise ValueError(f"Ditemukan {duplicate_count} nama planet duplikat.")

    sort_started = perf_counter()
    planets = planets.sort_values("kunci", kind="stable").reset_index(drop=True)
    sort_time_ms = (perf_counter() - sort_started) * 1000

    if return_sort_time:
        return planets, sort_time_ms
    return planets
