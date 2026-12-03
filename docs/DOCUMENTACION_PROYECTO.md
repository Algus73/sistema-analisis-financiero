# Sistema de Análisis Financiero
**Documentación Técnica del Proyecto**

- **Autor:** [Tu Nombre Completo] *(Trabajo individual con autorización docente)*
- **Materia / Curso:** [Nombre de la Materia]
- **Fecha:** Diciembre 2026
- **Repositorio de GitHub:** `https://github.com/TU_USUARIO/sistema-analisis-financiero`

---

## 1. Introducción
El presente proyecto integra herramientas de ingeniería de datos, visualización interactiva, aprendizaje automático (Machine Learning) y contenerización mediante Docker para construir un **Sistema de Análisis Financiero** funcional y escalable.

## 2. Problemática y Objetivos
### Problemática
Las organizaciones suelen manejar registros financieros dispersos, con errores de captura (valores nulos, duplicados, montos inválidos y formatos de fecha inconsistentes), lo que dificulta el cálculo oportuno de indicadores clave (KPIs) y la detección temprana de transacciones de alto riesgo financiero.

### Objetivo General
Desarrollar una aplicación web contenerizada que permita importar, limpiar, transformar, analizar y visualizar datos financieros, así como predecir el riesgo financiero mediante un modelo de Machine Learning seleccionado automáticamente.

### Objetivos Específicos
1. Implementar un flujo automatizado de limpieza y transformación de datos financieros en Python.
2. Construir un dashboard interactivo con KPIs, filtros dinámicos, gráficas y exportación de reportes.
3. Entrenar, comparar y seleccionar automáticamente el mejor modelo de clasificación entre tres algoritmos.
4. Orquestar la aplicación mediante Docker Compose con soporte para escalado horizontal y recuperación ante fallos.

---

## 3. Tecnologías Utilizadas
- **Lenguaje:** Python 3.11
- **Procesamiento de datos:** Pandas, NumPy
- **Visualización e Interfaz Web:** Streamlit, Plotly
- **Machine Learning:** Scikit-learn, Joblib
- **Contenedores y Orquestación:** Docker, Docker Compose, Nginx (Proxy inverso / Balanceador)
- **Control de Versiones:** Git y GitHub

---

## 4. Arquitectura del Sistema y Propuesta en Kubernetes
La aplicación se ejecuta localmente mediante dos contenedores colaborando en una red puente (`finanzas_net`):
- **Contenedor `app`:** Aplicación Streamlit con acceso a volúmenes persistentes (`./data` y `./models`).
- **Contenedor `nginx`:** Proxy inverso que expone el puerto `80` y balancea las peticiones hacia una o más réplicas de `app:8501`.

### Diagrama de Arquitectura en Kubernetes
```mermaid
flowchart TB
    User["Usuario / Navegador"] --> LB["LoadBalancer Service (Puerto 80)"]
    subgraph K8s["Clúster de Kubernetes"]
        LB --> Ingress["Ingress / Nginx"]
        subgraph Nodes["Worker Nodes"]
            Ingress --> Pod1["Pod: app-replica-1 (Streamlit :8501)"]
            Ingress --> Pod2["Pod: app-replica-2 (Streamlit :8501)"]
        end
        Deploy["Deployment (replicas: 2)"] -.-> Pod1
        Deploy -.-> Pod2
        Pod1 --> PVC["PersistentVolumeClaim (/data, /models)"]
        Pod2 --> PVC
    end
```

---

## 5. Propuesta de Implementación en la Nube (AWS)
Se selecciona **Amazon Web Services (AWS)** por su integración nativa con contenedores:
1. **Amazon ECR (Elastic Container Registry):** Almacenamiento de la imagen Docker personalizada del sistema.
2. **Amazon EKS (Elastic Kubernetes Service):** Orquestación del clúster de Kubernetes con nodos administrados (EC2).
3. **Application Load Balancer (ALB):** Exposición pública del servicio con balanceo de carga automático entre réplicas.
4. **Amazon EFS (Elastic File System):** Almacenamiento persistente compartido (`ReadWriteMany`) para los archivos CSV procesados y el modelo entrenado (`best_model.pkl`).

---

## 6. Gestión del Repositorio (Git y GitHub)
- **Ramas:** `main`, `develop` y 4 ramas `feature/` (`feature/ingesta-limpieza`, `feature/modelo-ml`, `feature/dashboard-kpis`, `feature/docker-orquestacion`).
- **Commits:** Más de 20 commits descriptivos siguiendo convención `feat:`, `chore:`, `docs:`.
- **Issues y Pull Requests:** 6 Issues clasificados con etiquetas y 4+ Pull Requests hacia `develop` y `main`.
*(Pegar aquí capturas de pantalla de las ramas, commits, Issues y Pull Requests en GitHub).*

---

## 7. Descripción, Limpieza y Transformación de Datos
- **Origen:** Dataset sintético financiero generado con `Faker` y `NumPy` (`data/raw/finanzas_raw.csv`, 330 registros iniciales, 9 columnas).
- **Limpieza:** Eliminación de duplicados, imputación de nulos, normalización de fechas (`pd.to_datetime(..., format="mixed")`), limpieza de texto y filtrado de montos inválidos ($\le 0$).
- **Transformaciones automatizadas:** Extracción de `anio`, `mes` y `periodo`; cálculo de `flujo_neto`; cálculo de `margen_pct`; categorización `nivel_monto` (`Bajo`, `Medio`, `Alto`).
*(Pegar aquí captura de la pestaña "Limpieza y Transformación" mostrando la comparación antes vs. después).*

---

## 8. Dashboard Interactivo
- **3 Filtros:** Rango de fechas, Sucursales, Categorías.
- **6 KPIs:** Ingresos Totales, Gastos Totales, Utilidad Neta, Ticket Promedio, Transacciones, Margen Neto (%).
- **6 Gráficas:** Línea (evolución mensual), Barras (categorías), Dona (método de pago), Boxplot (sucursales), Histograma (niveles de monto) y Heatmap (correlación).
- **Exportación:** Descarga directa en CSV.
*(Pegar aquí capturas del dashboard funcionando).*

---

## 9. Aprendizaje Automático (Machine Learning)
- **Problema:** Clasificación binaria de `riesgo_financiero` (`0 = Bajo`, `1 = Alto`).
- **Variables de entrada:** `tipo`, `categoria`, `sucursal`, `metodo_pago`, `monto`, `costo_operativo`, `mes`.
- **Algoritmos comparados:** Regresión Logística, Random Forest y Gradient Boosting (división 80/20).
- **Automatización:** Selección automática del mejor modelo según `F1-Score` y persistencia en `models/best_model.pkl`.
*(Pegar aquí captura de la tabla comparativa de métricas y de una predicción realizada en vivo).*

---

## 10. Contenedores Docker, Escalado y Recuperación
- **Construcción y ejecución:** `docker compose up -d --build`
- **Escalado horizontal (2 instancias):** `docker compose up -d --scale app=2`
- **Recuperación ante fallos:** `docker kill <id_contenedor>` seguido de `docker compose ps` mostrando el reinicio automático (`restart: always`).
*(Pegar aquí capturas de la terminal ejecutando `docker compose ps` antes y después del escalado y del fallo).*

---

## 11. Pruebas Funcionales y Conclusiones
### Pruebas Funcionales
- Carga y limpieza de CSV: Exitosa.
- Actualización dinámica de KPIs y gráficas con filtros: Exitosa.
- Entrenamiento, selección y predicción ML real: Exitosa.
- Escalado y recuperación en Docker: Exitosa.

### Conclusión Individual
El desarrollo de este sistema permitió integrar de manera práctica el ciclo completo de ciencia de datos e ingeniería de software: desde la ingesta y limpieza automatizada de datos financieros, pasando por la visualización interactiva y el entrenamiento comparativo de modelos de Machine Learning, hasta su despliegue reproducible y resiliente mediante contenedores Docker y Nginx.

---

## 12. Referencias
- Documentación oficial de Streamlit: https://docs.streamlit.io/
- Documentación oficial de Scikit-learn: https://scikit-learn.org/
- Documentación oficial de Docker Compose: https://docs.docker.com/compose/
- Repositorio del proyecto: `https://github.com/TU_USUARIO/sistema-analisis-financiero`
