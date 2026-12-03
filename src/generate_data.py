import os
import random
import numpy as np
import pandas as pd
from faker import Faker

fake = Faker("es_MX")
Faker.seed(42)
np.random.seed(42)
random.seed(42)


def generate_financial_dataset(n_rows: int = 320, output_path: str = "data/raw/finanzas_raw.csv"):
    """Genera un dataset financiero sintético con anomalías controladas para limpieza."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    categorias = ["Ventas", "Servicios", "Nómina", "Marketing", "Operaciones", "Tecnología"]
    sucursales = ["CDMX", "Monterrey", "Guadalajara", "Puebla", "Querétaro"]
    metodos_pago = ["Transferencia", "Tarjeta Crédito", "Tarjeta Débito", "Efectivo"]

    rows = []
    for i in range(1, n_rows + 1):
        tipo = random.choices(["Ingreso", "Gasto"], weights=[0.55, 0.45])[0]
        categoria = random.choice(["Ventas", "Servicios"]) if tipo == "Ingreso" else random.choice(
            ["Nómina", "Marketing", "Operaciones", "Tecnología"]
        )
        monto = round(np.random.uniform(500, 45000), 2)
        costo_operativo = round(monto * np.random.uniform(0.15, 0.65), 2) if tipo == "Ingreso" else round(monto * 0.1, 2)
        fecha = fake.date_between(start_date="-1y", end_date="today")
        sucursal = random.choice(sucursales)
        metodo = random.choice(metodos_pago)

        # Variable objetivo para clasificación: riesgo_financiero (0 = Bajo, 1 = Alto)
        riesgo = 1 if (tipo == "Gasto" and monto > 22000) or (metodo == "Efectivo" and monto > 15000) else 0

        # Introducir formatos inconsistentes en algunas fechas y texto
        fecha_str = fecha.strftime("%Y-%m-%d")
        if i % 15 == 0:
            fecha_str = fecha.strftime("%d/%m/%Y")
        if i % 20 == 0:
            sucursal = sucursal.lower() + "  "

        rows.append(
            {
                "id_transaccion": f"TRX-{1000 + i}",
                "fecha": fecha_str,
                "tipo": tipo,
                "categoria": categoria,
                "sucursal": sucursal,
                "metodo_pago": metodo,
                "monto": monto,
                "costo_operativo": costo_operativo,
                "riesgo_financiero": riesgo,
            }
        )

    df = pd.DataFrame(rows)

    # Introducir valores nulos
    for idx in random.sample(range(len(df)), 12):
        df.loc[idx, "monto"] = np.nan
    for idx in random.sample(range(len(df)), 8):
        df.loc[idx, "metodo_pago"] = None

    # Introducir registros inválidos (montos negativos o cero)
    for idx in random.sample(range(len(df)), 6):
        df.loc[idx, "monto"] = -abs(random.uniform(100, 5000))

    # Introducir duplicados
    duplicados = df.sample(10, random_state=42)
    df = pd.concat([df, duplicados], ignore_index=True)

    df.to_csv(output_path, index=False, encoding="utf-8")
    print(f"Dataset generado en {output_path} con {len(df)} registros.")


if __name__ == "__main__":
    generate_financial_dataset()
