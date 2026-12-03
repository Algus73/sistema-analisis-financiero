import os
import sys
import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.generate_data import generate_financial_dataset
from src.data_processor import process_financial_data
from src.ml_module import train_and_select_model, predict_single, MODEL_PATH

st.set_page_config(page_title="Sistema de Análisis Financiero", page_icon="📊", layout="wide")

RAW_PATH = "data/raw/finanzas_raw.csv"
CLEAN_PATH = "data/processed/finanzas_clean.csv"

if not os.path.exists(RAW_PATH):
    generate_financial_dataset(output_path=RAW_PATH)

st.title("📊 Sistema de Análisis Financiero")
st.caption("Importación, limpieza, análisis visual y predicción de riesgo financiero con Machine Learning")

# --- Carga de datos ---
st.sidebar.header("1. Fuente de Datos")
uploaded_file = st.sidebar.file_uploader("Importar archivo CSV (opcional)", type=["csv"])

if uploaded_file is not None:
    df_uploaded = pd.read_csv(uploaded_file)
    df_raw, df_clean, stats = process_financial_data(df_input=df_uploaded, output_path=CLEAN_PATH)
else:
    df_raw, df_clean, stats = process_financial_data(input_path=RAW_PATH, output_path=CLEAN_PATH)

df_clean["fecha"] = pd.to_datetime(df_clean["fecha"])

# --- Filtros interactivos (3 filtros) ---
st.sidebar.header("2. Filtros del Dashboard")
min_date, max_date = df_clean["fecha"].min().date(), df_clean["fecha"].max().date()
date_range = st.sidebar.date_input("Rango de fechas", value=(min_date, max_date), min_value=min_date, max_value=max_date)

sucursales_disp = sorted(df_clean["sucursal"].unique().tolist())
sucursales_sel = st.sidebar.multiselect("Sucursales", sucursales_disp, default=sucursales_disp)

categorias_disp = sorted(df_clean["categoria"].unique().tolist())
categorias_sel = st.sidebar.multiselect("Categorías", categorias_disp, default=categorias_disp)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_d, end_d = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
else:
    start_d, end_d = pd.to_datetime(min_date), pd.to_datetime(max_date)

df_filtered = df_clean[
    (df_clean["fecha"] >= start_d)
    & (df_clean["fecha"] <= end_d)
    & (df_clean["sucursal"].isin(sucursales_sel))
    & (df_clean["categoria"].isin(categorias_sel))
]

# --- Pestañas principales ---
tab1, tab2, tab3 = st.tabs(["📈 Dashboard Analítico", "🧹 Limpieza y Transformación", "🤖 Machine Learning"])

with tab1:
    if df_filtered.empty:
        st.warning("No hay datos para los filtros seleccionados.")
    else:
        # 6 KPIs calculados automáticamente
        ingresos = df_filtered[df_filtered["tipo"] == "Ingreso"]["monto"].sum()
        gastos = df_filtered[df_filtered["tipo"] == "Gasto"]["monto"].sum()
        utilidad = ingresos - gastos
        ticket_prom = df_filtered["monto"].mean()
        total_trx = len(df_filtered)
        margen_pct = ((ingresos - gastos) / ingresos * 100) if ingresos > 0 else 0.0

        k1, k2, k3, k4, k5, k6 = st.columns(6)
        k1.metric("Ingresos Totales", f"${ingresos:,.2f}")
        k2.metric("Gastos Totales", f"${gastos:,.2f}")
        k3.metric("Utilidad Neta", f"${utilidad:,.2f}")
        k4.metric("Ticket Promedio", f"${ticket_prom:,.2f}")
        k5.metric("Transacciones", f"{total_trx}")
        k6.metric("Margen Neto (%)", f"{margen_pct:.1f}%")

        st.divider()

        # 6 Gráficas con al menos 4 tipos diferentes
        c1, c2 = st.columns(2)
        with c1:
            # 1. Línea: Evolución temporal
            df_time = df_filtered.groupby(["periodo", "tipo"], as_index=False)["monto"].sum()
            fig_line = px.line(df_time, x="periodo", y="monto", color="tipo", markers=True,
                               title="1. Evolución Mensual de Ingresos vs. Gastos")
            st.plotly_chart(fig_line, use_container_width=True)

        with c2:
            # 2. Barras: Monto por categoría
            df_cat = df_filtered.groupby(["categoria", "tipo"], as_index=False)["monto"].sum()
            fig_bar = px.bar(df_cat, x="categoria", y="monto", color="tipo", barmode="group",
                             title="2. Monto Total por Categoría")
            st.plotly_chart(fig_bar, use_container_width=True)

        c3, c4 = st.columns(2)
        with c3:
            # 3. Dona (Pie): Distribución por método de pago
            df_pay = df_filtered.groupby("metodo_pago", as_index=False)["monto"].sum()
            fig_pie = px.pie(df_pay, names="metodo_pago", values="monto", hole=0.4,
                             title="3. Distribución por Método de Pago")
            st.plotly_chart(fig_pie, use_container_width=True)

        with c4:
            # 4. Boxplot: Distribución de montos por sucursal
            fig_box = px.box(df_filtered, x="sucursal", y="monto", color="tipo",
                             title="4. Dispersión de Montos por Sucursal")
            st.plotly_chart(fig_box, use_container_width=True)

        c5, c6 = st.columns(2)
        with c5:
            # 5. Histograma: Frecuencia de montos
            fig_hist = px.histogram(df_filtered, x="monto", nbins=25, color="nivel_monto",
                                    title="5. Histograma de Montos por Nivel")
            st.plotly_chart(fig_hist, use_container_width=True)

        with c6:
            # 6. Mapa de calor (Heatmap): Correlación numérica
            num_df = df_filtered[["monto", "costo_operativo", "flujo_neto", "margen_pct", "riesgo_financiero"]].corr()
            fig_heat = px.imshow(num_df, text_auto=".2f", color_continuous_scale="RdBu_r",
                                 title="6. Matriz de Correlación Financiera")
            st.plotly_chart(fig_heat, use_container_width=True)

        # Descarga de reporte en CSV
        st.download_button(
            label="⬇️ Descargar Reporte Filtrado (CSV)",
            data=df_filtered.to_csv(index=False).encode("utf-8"),
            file_name="reporte_financiero_filtrado.csv",
            mime="text/csv",
        )

with tab2:
    st.subheader("Comparación: Datos Originales vs. Datos Procesados")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Filas Originales", stats["filas_originales"])
    m2.metric("Filas Limpias", stats["filas_limpias"], delta=-stats["registros_removidos"])
    m3.metric("Nulos Corregidos", stats["nulos_originales"], delta=-stats["nulos_originales"])
    m4.metric("Duplicados Eliminados", stats["duplicados_originales"], delta=-stats["duplicados_originales"])

    col_a, col_b = st.columns(2)
    with col_a:
        st.write("**Muestra de Datos Originales (Raw)**")
        st.dataframe(df_raw.head(15), use_container_width=True)
    with col_b:
        st.write("**Muestra de Datos Limpios y Transformados**")
        st.dataframe(df_clean.head(15), use_container_width=True)

    st.download_button(
        label="⬇️ Descargar Dataset Limpio (CSV)",
        data=df_clean.to_csv(index=False).encode("utf-8"),
        file_name="finanzas_clean.csv",
        mime="text/csv",
    )

with tab3:
    st.subheader("Entrenamiento, Comparación y Predicción de Riesgo Financiero")
    st.write("Variables de entrada: `tipo`, `categoria`, `sucursal`, `metodo_pago`, `monto`, `costo_operativo`, `mes` | Variable objetivo: `riesgo_financiero` (0 = Bajo, 1 = Alto)")

    if st.button("🚀 Entrenar y Comparar Modelos"):
        with st.spinner("Entrenando Regresión Logística, Random Forest y Gradient Boosting..."):
            results_df, best_name = train_and_select_model(df_clean)
            st.session_state["ml_results"] = results_df
            st.session_state["best_model_name"] = best_name

    if "ml_results" in st.session_state:
        st.success(f"Mejor modelo seleccionado automáticamente: **{st.session_state['best_model_name']}** (guardado en `{MODEL_PATH}`)")
        st.dataframe(st.session_state["ml_results"], use_container_width=True)

    st.divider()
    st.subheader("🔮 Realizar Nueva Predicción")
    with st.form("prediction_form"):
        fc1, fc2, fc3 = st.columns(3)
        p_tipo = fc1.selectbox("Tipo", ["Ingreso", "Gasto"])
        p_cat = fc2.selectbox("Categoría", sorted(df_clean["categoria"].unique()))
        p_suc = fc3.selectbox("Sucursal", sorted(df_clean["sucursal"].unique()))

        fc4, fc5, fc6, fc7 = st.columns(4)
        p_pago = fc4.selectbox("Método de Pago", sorted(df_clean["metodo_pago"].unique()))
        p_monto = fc5.number_input("Monto ($)", min_value=10.0, max_value=500000.0, value=18500.0, step=500.0)
        p_costo = fc6.number_input("Costo Operativo ($)", min_value=0.0, max_value=250000.0, value=4500.0, step=100.0)
        p_mes = fc7.slider("Mes", min_value=1, max_value=12, value=6)

        submitted = st.form_submit_button("Predecir Riesgo")
        if submitted:
            if not os.path.exists(MODEL_PATH):
                st.error("Primero entrena los modelos haciendo clic en 'Entrenar y Comparar Modelos'.")
            else:
                pred, proba = predict_single(
                    {
                        "tipo": p_tipo,
                        "categoria": p_cat,
                        "sucursal": p_suc,
                        "metodo_pago": p_pago,
                        "monto": p_monto,
                        "costo_operativo": p_costo,
                        "mes": p_mes,
                    }
                )
                etiqueta = "🔴 Riesgo Alto (1)" if pred == 1 else "🟢 Riesgo Bajo (0)"
                prob_txt = f" (Probabilidad de riesgo alto: {proba*100:.1f}%)" if proba is not None else ""
                st.info(f"**Resultado de la predicción:** {etiqueta}{prob_txt}")
