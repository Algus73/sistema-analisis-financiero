import os
import pandas as pd
import numpy as np


def process_financial_data(
    input_path: str = "data/raw/finanzas_raw.csv",
    output_path: str = "data/processed/finanzas_clean.csv",
    df_input: pd.DataFrame = None,
):
    """Limpia, valida y transforma el dataset financiero, devolviendo el DataFrame limpio y métricas."""
    df_raw = df_input.copy() if df_input is not None else pd.read_csv(input_path)

    stats = {
        "filas_originales": len(df_raw),
        "nulos_originales": int(df_raw.isna().sum().sum()),
        "duplicados_originales": int(df_raw.duplicated().sum()),
        "invalidos_monto": int((df_raw["monto"] <= 0).sum()) if "monto" in df_raw.columns else 0,
    }

    df = df_raw.copy()

    # 1. Eliminar duplicados
    df = df.drop_duplicates()

    # 2. Normalizar formatos de texto (sucursal, tipo, categoria, metodo_pago)
    for col in ["sucursal", "tipo", "categoria", "metodo_pago"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
            df.loc[df[col].isin(["nan", "None", ""]), col] = np.nan

    if "sucursal" in df.columns:
        df["sucursal"] = df["sucursal"].str.title()
        df["sucursal"] = df["sucursal"].replace({"Cdmx": "CDMX"})

    # 3. Normalizar fechas con formatos inconsistentes
    df["fecha"] = pd.to_datetime(df["fecha"], format="mixed", dayfirst=True, errors="coerce")
    df = df.dropna(subset=["fecha"])

    # 4. Tratamiento de registros inválidos y valores nulos
    df = df[df["monto"].notna() & (df["monto"] > 0)]
    if "metodo_pago" in df.columns:
        moda_pago = df["metodo_pago"].mode()[0] if not df["metodo_pago"].mode().empty else "Transferencia"
        df["metodo_pago"] = df["metodo_pago"].fillna(moda_pago)
    if "costo_operativo" in df.columns:
        df["costo_operativo"] = df["costo_operativo"].fillna(df["costo_operativo"].median())

    # 5. Transformaciones automatizadas (4+ operaciones)
    # T1: Extracción de año y mes
    df["anio"] = df["fecha"].dt.year
    df["mes"] = df["fecha"].dt.month
    df["periodo"] = df["fecha"].dt.to_period("M").astype(str)

    # T2: Cálculo de flujo neto (positivo para ingresos, negativo para gastos)
    df["flujo_neto"] = np.where(df["tipo"] == "Ingreso", df["monto"] - df["costo_operativo"], -df["monto"])

    # T3: Cálculo de margen porcentual
    df["margen_pct"] = np.where(
        df["tipo"] == "Ingreso",
        ((df["monto"] - df["costo_operativo"]) / df["monto"]) * 100,
        0.0,
    ).round(2)

    # T4: Categorización del nivel de monto
    df["nivel_monto"] = pd.cut(
        df["monto"],
        bins=[0, 10000, 25000, float("inf")],
        labels=["Bajo", "Medio", "Alto"],
    ).astype(str)

    stats["filas_limpias"] = len(df)
    stats["nulos_finales"] = int(df.isna().sum().sum())
    stats["duplicados_finales"] = int(df.duplicated().sum())
    stats["registros_removidos"] = stats["filas_originales"] - stats["filas_limpias"]

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False, encoding="utf-8")

    return df_raw, df, stats


if __name__ == "__main__":
    _, df_clean, summary = process_financial_data()
    print("Resumen de limpieza:", summary)
    print("Columnas finales:", list(df_clean.columns))
