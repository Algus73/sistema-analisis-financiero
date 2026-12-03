# Sistema de Análisis Financiero

Aplicación web interactiva para la importación, limpieza, transformación, análisis visual y predicción mediante Machine Learning de datos financieros, contenerizada con Docker y Docker Compose.

> **Nota:** Proyecto desarrollado de forma individual con autorización docente.

## Tecnologías Utilizadas
- **Lenguaje:** Python 3.11
- **Procesamiento de datos:** Pandas, NumPy
- **Visualización y UI:** Streamlit, Plotly
- **Machine Learning:** Scikit-learn, Joblib
- **Contenedores y Orquestación:** Docker, Docker Compose, Nginx

## Estructura del Proyecto
- `data/raw/`: Dataset original sin procesar.
- `data/processed/`: Dataset limpio y transformado.
- `models/`: Modelo de Machine Learning entrenado (`best_model.pkl`).
- `src/`: Módulos de generación de datos, limpieza/transformación y ML.
- `app/`: Dashboard interactivo en Streamlit.
- `nginx/`: Configuración del proxy inverso / balanceador de carga.

## Instrucciones de Ejecución

### Con Docker Compose (Recomendado)
```bash
docker compose up -d --build
```
Acceder en el navegador a: `http://localhost`

### Escalado horizontal y recuperación
```bash
# Escalar a 2 instancias de la app
docker compose up -d --scale app=2

# Verificar contenedores
docker compose ps

# Simular fallo y verificar recuperación automática
docker kill <nombre_o_id_contenedor_app>
docker compose ps
```
