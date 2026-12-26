"""Download the raw file, check it is the expected one, and load it into DuckDB."""
import hashlib
import urllib.request
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "online_retail.csv"
URL = (
    "https://raw.githubusercontent.com/databricks/Spark-The-Definitive-Guide/"
    "4ba5601eb9b9aed1d01ab79775e3af228216ff6f/data/retail-data/all/online-retail-dataset.csv"
)
SHA256 = "a2f79bbdd4463df6db8a3f5a50b9c980ae8f645a370bf5e2c0d6097f9e817b05"


def download() -> Path:
    if not RAW.exists():
        RAW.parent.mkdir(exist_ok=True)
        urllib.request.urlretrieve(URL, RAW)
    digest = hashlib.sha256(RAW.read_bytes()).hexdigest()
    if digest != SHA256:
        raise ValueError(f"{RAW} has an unexpected checksum: {digest}")
    return RAW


def sql(name: str) -> str:
    return (ROOT / "sql" / name).read_text()


def load() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.execute(
        "CREATE TABLE raw_transactions AS "
        "SELECT * FROM read_csv(?, header=true, all_varchar=true)",
        [str(download())],
    )
    con.execute(sql("01_clean_transactions.sql"))
    return con
