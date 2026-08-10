"""Carregamento e preparação dos dados para o dashboard."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent.parent
CAMINHO_BASE = RAIZ / "data" / "output" / "residuos.parquet"


def carregar_base(caminho: Path | None = None) -> pd.DataFrame:
    caminho = caminho or CAMINHO_BASE
    if not caminho.exists():
        return pd.DataFrame()
    df = pd.read_parquet(caminho)
    df["data_coleta"] = pd.to_datetime(df["data_coleta"], errors="coerce")
    df["ano_mes"] = df["data_coleta"].dt.to_period("M").astype(str)
    df["quantidade_kg"] = df.apply(
        lambda r: r["quantidade"] * 1000 if r["unidade_medida"] == "T"
        else (r["quantidade"] if r["unidade_medida"] == "KG" else None),
        axis=1,
    )
    return df
