
import streamlit as st
import pandas as pd
import requests
from io import StringIO
import plotly.express as px
import gspread
from google.oauth2.service_account import Credentials

# -----------------------------------
# CONFIG
# -----------------------------------

st.set_page_config(
    page_title="Leveling Dashboard",
    layout="wide"
)

st.title("🚀 Leveling Dashboard")

@st.cache_resource
def connect_sheet():

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]

    creds = Credentials.from_service_account_file(
        "credentials.json",
        scopes=scopes
    )

    client = gspread.authorize(creds)

    spreadsheet = client.open_by_url(
        "https://docs.google.com/spreadsheets/d/1sTfSu3-l-uwcuG5ZHFWr9f52LeyMVxf725PvNEr89cU/edit?gid=1031961666#gid=1031961666"
    )

    worksheet = spreadsheet.worksheet(
        "LEVELING_REQUESTS"
    )

    worksheet = spreadsheet.worksheet(
        "LEVELING_REQUESTS"
    )

    return worksheet

@st.cache_resource
def connect_tts():

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]

    creds = Credentials.from_service_account_file(
        "credentials.json",
        scopes=scopes
    )

    client = gspread.authorize(creds)

    spreadsheet = client.open_by_url(
        "https://docs.google.com/spreadsheets/d/1sTfSu3-l-uwcuG5ZHFWr9f52LeyMVxf725PvNEr89cU/edit"
    )

    return spreadsheet.worksheet("TTS")
# -----------------------------------
# URLS
# -----------------------------------

tla_url = "https://docs.google.com/spreadsheets/d/e/2PACX-1vRcHOe5fDj5ZxevX-UVrss99jSXfvYIlgoM4EHFwYw9Fpl-NUOgyc63kh2PzEtkmCujSq_jgxR7kRnf/pub?gid=1988166385&single=true&output=csv"

responses_url = "https://docs.google.com/spreadsheets/d/e/2PACX-1vRcHOe5fDj5ZxevX-UVrss99jSXfvYIlgoM4EHFwYw9Fpl-NUOgyc63kh2PzEtkmCujSq_jgxR7kRnf/pub?gid=1163156776&single=true&output=csv"

graduates_url = "https://docs.google.com/spreadsheets/d/e/2PACX-1vRcHOe5fDj5ZxevX-UVrss99jSXfvYIlgoM4EHFwYw9Fpl-NUOgyc63kh2PzEtkmCujSq_jgxR7kRnf/pub?gid=2090496875&single=true&output=csv"

# -----------------------------------
# LOAD SHEET
# -----------------------------------

@st.cache_data(ttl=300)
def load_sheet(url):

    response = requests.get(url)

    response.encoding = "utf-8"

    df = pd.read_csv(
        StringIO(
            response.text
        )
    )

    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
    )

    df = df.loc[
        :,
        ~df.columns.str.contains("^Unnamed")
    ]

    df = df.replace(
    r'^\s*$',
    pd.NA,
    regex=True
    )

    df = df.dropna(
        how="all"
    )
    return df
# -----------------------------------
# READ DATA
# -----------------------------------

try:

    tla_df = load_sheet(tla_url)
    responses_df = load_sheet(responses_url)
    graduates_df = load_sheet(graduates_url)

except Exception as e:

    st.error(f"Error cargando datos: {e}")
    st.stop()

# -----------------------------------
# CLEAN IDS
# -----------------------------------

def clean_text_column(df, col):

    if col in df.columns:

        df[col] = (
            df[col]
            .fillna("")
            .astype(str)
            .str.replace(".0", "", regex=False)
            .str.strip()
        )

if "ID" in tla_df.columns:
    clean_text_column(tla_df, "ID")

if "ID" in responses_df.columns:
    clean_text_column(responses_df, "ID")

clean_text_column(
    tla_df,
    "Link al Back Office del estudiante"
)

clean_text_column(
    graduates_df,
    "BO del estudiante"
)
# -----------------------------------
# FECHAS Y SLA
# -----------------------------------

if "Date" in tla_df.columns:

    tla_df["Date"] = pd.to_datetime(
        tla_df["Date"],
        errors="coerce"
    )

    today = pd.Timestamp.now()

    tla_df["Dias Abierto"] = (
        today - tla_df["Date"]
    ).dt.days

    def calcular_sla(row):

        status = str(
            row.get("Status", "")
        ).lower()

        dias = row.get(
            "Dias Abierto",
            None
        )

        if pd.isna(dias):
            return "⚪ Sin fecha"

        if "cerrado" in status:
            return "⚪ Cerrado"

        if dias <= 3:
            return f"🟢 {int(dias)} días"

        elif dias <= 7:
            return f"🟡 {int(dias)} días"

        else:
            return f"🔴 {int(dias)} días"

    tla_df["SLA"] = tla_df.apply(
        calcular_sla,
        axis=1
    )
# -----------------------------------
# MENU
# -----------------------------------

menu = st.sidebar.radio(
    "📂 Navegación",
    [
        "Nueva Solicitud",
        "Asignar Tutor",
        "Dashboard",
        "Buscar ID",
        "Métricas"
    ]
)
# -----------------------------------
# NUEVA SOLICITUD
# -----------------------------------

if menu == "Nueva Solicitud":

    st.header("📝 Nueva Solicitud")

    fecha = st.date_input(
        "Fecha",
        value=pd.Timestamp.now()
    )

    student_id = st.text_input(
        "ID de la solicitud"
    )

    backoffice = st.text_input(
        "Backoffice"
    )

    estudiante = st.text_input(
        "Nombre del estudiante"
    )

    edad = st.number_input(
        "Edad",
        min_value=5,
        max_value=17,
        step=1
    )

    graduado = st.selectbox(
        "¿Es graduado?",
        ["No", "Sí"]
    )

    cursos_disponibles = [
        "Python 10-12",
        "Python Pro",
        "Scratch 8-9",
        "Scratch 10-12",
        "Web",
        "FWD",
        "FWD Pro",
        "Roblox 8-9",
        "Roblox 10-12",
        "UNITY",
        "Digital Creativity 8-9",
        "Digital Creativity 10-12",
        "Graphic Design",
        "Illustration",
        "Minecraft",
        "Minecraft Level 2",
        "Drawing on Paper",
        "Math 8-10",
        "Math 10-12",
        "Early Math 5-8",
        "FunTech"
    ]

    curso = st.selectbox(
        "Curso a ofrecer",
        sorted(cursos_disponibles)
    )

    solicitud = st.selectbox(
        "Tipo de solicitud",
        [
            "🟢 Leveling",
            "🔵 DEMO Class",
            "🟡 Validation of age / prior knowledge",
            "🟠 Refund risk / low motivation",
            "🟣 SEN student",
            "🔴 Bad sale / expectations were not met"
        ]
    )

    observaciones = st.text_area(
        "Observaciones"
    )

    creado_por = st.text_input(
        "Creado por"
    )

    if st.button("Guardar Solicitud"):

        worksheet = connect_sheet()

        worksheet.append_row([
            str(fecha),      # Fecha
            student_id,      # ID
            estudiante,      # Estudiante
            edad,            # Edad
            backoffice,      # Backoffice
            graduado,        # Graduado
            curso,           # Curso
            solicitud,       # Solicitud
            "Abierto",       # Estado
            creado_por,      # Creado por
            observaciones,   # Observaciones
            "",              # TL
            "",              # Tutor
            ""               # Mensaje
        ])

        st.success(
            "✅ Solicitud creada correctamente"
        )
# -----------------------------------
# ASIGNAR TUTOR 
# -----------------------------------
elif menu == "Asignar Tutor":

    st.header("👨‍🏫 Asignar Tutor")
    worksheet = connect_sheet()

    solicitudes = worksheet.get_all_records()

    pendientes_df = pd.DataFrame(
        solicitudes
    )

    pendientes_df = pendientes_df[
        pendientes_df["Estado"]
        .astype(str)
        .str.lower()
        == "abierto"
    ]
    if pendientes_df.empty:
        st.success("No hay solicitudes pendientes")

    else:

        caso = st.selectbox(
            "Selecciona un caso",
            pendientes_df["ID"].astype(str)
        )
    fila = pendientes_df[
        pendientes_df["ID"].astype(str) == str(caso)
    ].iloc[0]

    st.write("### Información")
    st.write(f"**Estudiante:** {fila['Estudiante']}")
    st.write(f"**Edad:** {fila['Edad']}")
    st.write(f"**Curso:** {fila['Curso']}")
    st.write(f"**Solicitud:** {fila['Solicitud']}")
    st.write(f"**Graduado:** {fila['Graduado']}")

    # -------------------------
    # CARGAR SOLICITUDES NUEVAS
    # -------------------------

    worksheet = connect_sheet()

    solicitudes = worksheet.get_all_records()

    solicitudes_df = pd.DataFrame(solicitudes)

    tts_ws = connect_tts()

    tts_data = tts_ws.get_all_records()

    tts_df = pd.DataFrame(tts_data)

    # -------------------------
    # TUTORES Y CASOS ABIERTOS
    # -------------------------

    tutor_casos = (
        tla_df[
            tla_df["Status"]
            .astype(str)
            .str.contains(
                "Abierto|Pendiente",
                case=False,
                na=False
            )
        ]
        .groupby("Tutor")
        .size()
        .to_dict()
    )

    curso_solicitado = fila["Curso"]

    tutores_curso = tts_df[
        tts_df[curso_solicitado]
        .astype(str)
        .str.upper()
        == "TRUE"
    ]

    tutor_options = []

    for _, tutor_row in tutores_curso.iterrows():

        tutor = tutor_row["Name"]

        cantidad = tutor_casos.get(
            tutor,
            0
        )

        tutor_options.append(
            f"{tutor} ({cantidad})"
        )
    tl_options = sorted(
        tla_df["TL"]
        .dropna()
        .astype(str)
        .unique()
    )

    tl_seleccionado = st.selectbox(
        "TL",
        tl_options
    )

    tutor_seleccionado = st.selectbox(
        "Tutor",
        tutor_options
    )

    if not tutor_options:
        st.error(
            f"No hay tutores configurados para el curso: {curso_solicitado}"
        )
        st.stop()

    if st.button("Asignar Tutor"):
        if not tutor_seleccionado:
            st.error("Debes seleccionar un tutor")
            st.stop()

        tutor_seleccionado = (
            str(tutor_seleccionado)
            .split("(")[0]
            .strip()
        )

    mensaje = f"""
Hola {tutor_seleccionado},

Tienes una nueva solicitud de Leveling.

👦 Estudiante: {fila['Estudiante']}
🎂 Edad: {fila['Edad']}
🆔 ID: {fila['ID']}
📚 Curso solicitado: {fila['Curso']}
📋 Tipo de solicitud: {fila['Solicitud']}

📝 Observaciones: {fila['Observaciones']}

📝 Después de realizar la sesión, completa el reporte aquí:

https://docs.google.com/forms/d/e/1FAIpQLSegzGGAwN9u5SLUsXszXX6eSzgsmZL2kctmJUyenpgn07g36g/viewform

Gracias.
"""
    # Buscar fila en Google Sheet

    ids_sheet = worksheet.col_values(2)

    for i, valor in enumerate(ids_sheet):

        if str(valor).strip() == str(fila["ID"]).strip():

            fila_sheet = i + 1

            worksheet.update_cell(
                fila_sheet,
                12,
                tl_seleccionado
            )

            worksheet.update_cell(
                fila_sheet,
                13,
                tutor_seleccionado
            )

            worksheet.update_cell(
                fila_sheet,
                14,
                mensaje
            )

            worksheet.update_cell(
                fila_sheet,
                9,
                "Pendiente"
            )

            break

    st.success(
        "✅ Tutor asignado correctamente"
    )

    st.subheader("📨 Mensaje para enviar al tutor")
    st.code(
        mensaje,
        language=None
    )
# -----------------------------------
# FILTRO DE FECHAS
# -----------------------------------
elif "Date" in tla_df.columns:

    fechas_validas = tla_df[
        tla_df["Date"].notna()
    ]["Date"]

    if not fechas_validas.empty:

        fecha_min = fechas_validas.min()
        fecha_max = fechas_validas.max()

        rango_fechas = st.sidebar.date_input(
            "📅 Rango de fechas",
            value=(
                fecha_min.date(),
                fecha_max.date()
            )
        )
# -----------------------------------
# BOTON ACTUALIZAR
# -----------------------------------

if st.sidebar.button("🔄 Actualizar datos"):

    st.cache_data.clear()
    st.rerun()

# -----------------------------------
# DASHBOARD
# -----------------------------------

if menu == "Dashboard":

    st.subheader("📊 Resumen General")
    # Solo casos válidos con solicitud

    tla_valid_df = tla_df[
        tla_df["Solicitud"]
        .fillna("")
        .astype(str)
        .str.strip()
        != ""
    ].copy()

    total = len(tla_valid_df)
    sla_verde = len(
    tla_valid_df[
        tla_valid_df["SLA"]
        .astype(str)
        .str.contains("🟢")
          ]
    )

    sla_amarillo = len(
        tla_valid_df[
            tla_valid_df["SLA"]
            .astype(str)
            .str.contains("🟡")
        ]
    )

    sla_rojo = len(
        tla_valid_df[
            tla_valid_df["SLA"]
            .astype(str)
            .str.contains("🔴")
        ]
    )
    abiertos = len(
    tla_df[
        (
            tla_df["Status"]
            .astype(str)
            .str.contains(
                "Abierto",
                case=False,
                na=False
            )
        )
        &
        (
            tla_df["Solicitud"]
            .fillna("")
            .astype(str)
            .str.strip()
            != ""
        )
    ]
)

    pendientes = len(
        tla_valid_df[
            tla_valid_df["Status"]
            .astype(str)
            .str.contains(
                "Pendiente",
                case=False,
                na=False
            )
        ]
    )

    cerrados = len(
        tla_valid_df[
            tla_valid_df["Status"]
            .astype(str)
            .str.contains(
                "Cerrado",
                case=False,
                na=False
            )
        ]
    )

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("📋 Total", total)
    k2.metric("🟢 Cerrados", cerrados)
    k3.metric("🟡 Pendientes", pendientes)
    k4.metric("🔴 Vencidos", sla_rojo)

    st.sidebar.subheader("Filtros")


    tutores_unicos = []
    for valor in tla_df["Tutor"].dropna():

        for tutor in str(valor).split(","):

            tutor = tutor.strip()

            if tutor:
                tutores_unicos.append(tutor)

    tutor_options = sorted(
        list(set(tutores_unicos))
    )


    tl_options = sorted(
        tla_df["TL"]
        .dropna()
        .astype(str)
        .unique()
    ) if "TL" in tla_df.columns else []


    cursos_unicos = []
    for valor in tla_df["Curso ACTUAL"].dropna():

        for curso in str(valor).split(","):

            curso = curso.strip()

            if curso:
                cursos_unicos.append(curso)

    course_options = sorted(
        list(set(cursos_unicos))
    )


    request_options = sorted(
        tla_df["Solicitud"]
        .dropna()
        .astype(str)
        .unique()
    ) if "Solicitud" in tla_df.columns else []




    status_options = sorted(
        tla_df["Status"]
        .dropna()
        .astype(str)
        .unique()
    ) if "Status" in tla_df.columns else []


    selected_tutor = st.sidebar.multiselect(
        "Tutor",
        tutor_options
    )


    selected_tl = st.sidebar.multiselect(
        "TL",
        tl_options
    )


    selected_course = st.sidebar.multiselect(
        "Curso",
        course_options
    )


    selected_request = st.sidebar.multiselect(
        "Solicitud",
        request_options
    )


    selected_status = st.sidebar.multiselect(
        "Estado",
        status_options
    )


    filtered_df = tla_df.copy()


    if selected_tutor:

        filtered_df = filtered_df[
            filtered_df["Tutor"]
            .fillna("")
            .apply(
                lambda x: any(
                    tutor.strip() in selected_tutor
                    for tutor in str(x).split(",")
                )
            )
        ]


    if selected_tl:


        filtered_df = filtered_df[
            filtered_df["TL"]
            .isin(selected_tl)
        ]


    if selected_course:
        filtered_df = filtered_df[
            filtered_df["Curso ACTUAL"]
            .fillna("")
            .apply(
                lambda x: any(
                    curso.strip() in selected_course
                    for curso in str(x).split(",")
                )
            )
        ]


    if selected_request:


        filtered_df = filtered_df[
            filtered_df["Solicitud"]
            .isin(selected_request)
        ]


    if selected_status:


        filtered_df = filtered_df[
            filtered_df["Status"]
            .isin(selected_status)
        ]


    
    if (
        "Date" in filtered_df.columns
        and len(rango_fechas) == 2
    ):


        fecha_inicio = pd.Timestamp(
            rango_fechas[0]
        )


        fecha_fin = pd.Timestamp(
            rango_fechas[1]
        )


        filtered_df = filtered_df[
            (
                filtered_df["Date"]
                >= fecha_inicio
            )
            &
            (
                filtered_df["Date"]
                <= fecha_fin
            )
        ]
    dashboard_df = filtered_df.copy()


    if "Status" in dashboard_df.columns:


        dashboard_df["Estado"] = (
            dashboard_df["Status"]
            .astype(str)
            .apply(
                lambda x:
                f"🔴 {x}"
                if "abierto" in x.lower()
                else (
                    f"🟡 {x}"
                    if "pendiente" in x.lower()
                    else (
                        f"🟢 {x}"
                        if "cerrado" in x.lower()
                        else f"🔵 {x}"
                    )
                )
            )
        )


    columnas_visibles = [
        col for col in [
            "ID",
            "Tutor",
            "TL",
            "Curso ACTUAL",
            "Estado",
            "SLA",
            "Dias Abierto",
            "Solicitud"
        ]
        if col in dashboard_df.columns
    ]


    dashboard_df = dashboard_df[
        columnas_visibles
    ]
    
    if "Dias Abierto" in dashboard_df.columns:
        dashboard_df = dashboard_df.sort_values(
            by="Dias Abierto",
            ascending=False,
            na_position="last"
        )
    st.subheader("📋 Casos")


    st.dataframe(
        dashboard_df,
        use_container_width=True,
        height=650
    )

    # =====================================
    # MÉTRICAS
    # =====================================
elif menu == "Métricas":

    st.header("📊 Dashboard Ejecutivo ISM")

    ism_df = tla_df[
        tla_df["Solicitud"]
        .fillna("")
        .astype(str)
        .str.strip()
        != ""
    ].copy()

    # LIMPIAR SOLICITUDES
    ism_df["Solicitud"] = (
        ism_df["Solicitud"]
        .astype(str)
        .str.strip()
    )

    # =====================================
    # KPIs
    # =====================================

    total_levelings = len(ism_df)

    cerrados_df = ism_df[
        ism_df["Status"]
        .astype(str)
        .str.contains(
            "Cerrado",
            case=False,
            na=False
        )
    ]

    total_cerrados = len(cerrados_df)

    criticos_df = ism_df[
        (
            ism_df["Status"]
            .astype(str)
            .str.contains(
                "Abierto|Pendiente",
                case=False,
                na=False
            )
        )
        &
        (
            ism_df["Dias Abierto"] > 7
        )
    ]

    total_criticos = len(criticos_df)

    tiempo_promedio = round(
        cerrados_df["Dias Abierto"].mean(),
        1
    ) if not cerrados_df.empty else 0

    k1, k2, k3, k4 = st.columns(4)

    k1.metric(
        "📋 Total Levelings",
        total_levelings
    )

    k2.metric(
        "✅ Cerrados",
        total_cerrados
    )

    k3.metric(
        "🚨 Críticos",
        total_criticos
    )

    k4.metric(
        "⏱️ Promedio Cierre",
        f"{tiempo_promedio} días"
    )

    st.divider()

    # =====================================
    # TENDENCIA LEVELINGS
    # =====================================

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("📈 Tendencia de Levelings")

        tendencia_df = ism_df[
            ism_df["Date"].notna()
        ].copy()

        if not tendencia_df.empty:

            tendencia_df["Mes"] = (
                tendencia_df["Date"]
                .dt.to_period("M")
                .astype(str)
            )

            tendencia = (
                tendencia_df
                .groupby("Mes")
                .size()
                .reset_index(name="Levelings")
            )

            fig = px.line(
                tendencia,
                x="Mes",
                y="Levelings",
                markers=True,
                template="plotly_white"
            )

            fig.update_layout(
                height=400
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    with col2:

        st.subheader("📉 Tendencia de Cerrados")

        if not cerrados_df.empty:

            cerrados_df = cerrados_df.copy()

            cerrados_df["Mes"] = (
                cerrados_df["Date"]
                .dt.to_period("M")
                .astype(str)
            )

            cerrados_mes = (
                cerrados_df
                .groupby("Mes")
                .size()
                .reset_index(name="Cerrados")
            )

            fig = px.area(
                cerrados_mes,
                x="Mes",
                y="Cerrados",
                template="plotly_white"
            )

            fig.update_layout(
                height=400
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    st.divider()

    # =====================================
    # TOP TUTORES
    # =====================================

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("🏆 Top 10 Tutores")

        tutores = []

        for valor in ism_df["Tutor"].dropna():

            for tutor in str(valor).split(","):

                tutor = tutor.strip()

                if tutor:
                    tutores.append(tutor)

        tutor_stats = (
            pd.Series(tutores)
            .value_counts()
            .head(10)
            .reset_index()
        )

        tutor_stats.columns = [
            "Tutor",
            "Casos"
        ]

        fig = px.bar(
            tutor_stats,
            x="Casos",
            y="Tutor",
            orientation="h",
            text="Casos",
            template="plotly_white"
        )

        fig.update_layout(
            height=500,
            yaxis={
                "categoryorder":
                "total ascending"
            }
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # =====================================
    # TOP CURSOS
    # =====================================

    with col2:

        st.subheader("📚 Top Cursos")

        cursos = []

        for valor in ism_df["Curso ACTUAL"].dropna():

            for curso in str(valor).split(","):

                curso = curso.strip()

                if curso:
                    cursos.append(curso)

        curso_stats = (
            pd.Series(cursos)
            .value_counts()
            .head(10)
            .reset_index()
        )

        curso_stats.columns = [
            "Curso",
            "Casos"
        ]

        fig = px.bar(
            curso_stats,
            x="Casos",
            y="Curso",
            orientation="h",
            text="Casos",
            template="plotly_white"
        )

        fig.update_layout(
            height=500,
            yaxis={
                "categoryorder":
                "total ascending"
            }
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()
    
    st.subheader("📋 Distribución de Solicitudes")



    solicitud_stats = (
        ism_df["Solicitud"]
        .value_counts()
        .reset_index()
    )

    solicitud_stats.columns = [
        "Solicitud",
        "Casos"
    ]

    color_map = {
        "🟡 Validation of age / prior knowledge": "#F7DA72",
        "🔵 DEMO Class": "#0B57D0",
        "🟢 Leveling": "#16A34A",
        "🟠 Refund risk / low motivation": "#E67E00",
        "🟣 SEN student": "#A855F7",
        "🔴 Bad sale / expectations were not met": "#DC2626"
    }

    fig = px.pie(
        solicitud_stats,
        names="Solicitud",
        values="Casos",
        hole=0.55,
        color="Solicitud",
        color_discrete_map=color_map,
        category_orders={
            "Solicitud": [
                "🟡 Validation of age / prior knowledge",
                "🔵 DEMO Class",
                "🟢 Leveling",
                "🟠 Refund risk / low motivation",
                "🟣 SEN student",
                "🔴 Bad sale / expectations were not met"
            ]
        },
        template="plotly_white"
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    fig.update_layout(
        height=550,
        showlegend=True
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )
    # =====================================
    # CASOS CRÍTICOS
    # =====================================

    st.subheader("🚨 Casos Críticos")

    st.dataframe(
        criticos_df[
            [
                "ID",
                "Tutor",
                "TL",
                "Curso ACTUAL",
                "Status",
                "Dias Abierto"
            ]
        ],
        use_container_width=True,
        height=350
    )
# -----------------------------------
# SEARCH ID
# -----------------------------------

elif menu == "Buscar ID":

    st.subheader(
        "🔎 Buscar estudiante"
    )

    search_id = st.text_input(
        "Ingrese el ID"
    )

    if search_id:

        search_id = (
            str(search_id)
            .replace(".0", "")
            .strip()
        )

        tla_result = tla_df[
            tla_df["ID"]
            .astype(str)
            .str.strip()
            == search_id
        ]

        response_result = responses_df[
            responses_df["ID"]
            .astype(str)
            .str.strip()
            == search_id
        ]

        if tla_result.empty:

            st.error(
                "No se encontró el ID en TLA"
            )

        else:

            caso = tla_result.iloc[0]

            st.success(
                "Caso encontrado"
            )

            st.subheader(
                "📋 Resumen Ejecutivo"
            )

            col1, col2 = st.columns(2)

            with col1:

                st.write(
                    f"**ID:** {caso.get('ID','-')}"
                )

                st.write(
                    f"**Tutor:** {caso.get('Tutor','-')}"
                )

                st.write(
                    f"**TL:** {caso.get('TL','-')}"
                )

            with col2:

                st.write(
                    f"**Curso:** {caso.get('Curso ACTUAL','-')}"
                )

                st.write(
                    f"**Estado:** {caso.get('Status','-')}"
                )

            if "Solicitud" in caso.index:

                st.info(
                    caso["Solicitud"]
                )

            st.divider()

            st.subheader(
                "📄 Información TLA"
            )

            st.dataframe(
                tla_result,
                use_container_width=True
            )

            # ---------------------
            # RESPONSES
            # ---------------------

            if not response_result.empty:

                st.divider()

                st.subheader(
                    "🧠 Resumen para CS / ISM"
                )

                respuesta = response_result.iloc[0]

                curso = respuesta.get(
                    "Curso",
                    "-"
                )

                tipo_grupo = respuesta.get(
                    "Tipo de grupo:",
                    "-"
                )

                nivel = respuesta.get(
                    "Nivel sugerido:",
                    "-"
                )

                resultado = respuesta.get(
                    "Resultado nivelación:  (información para CS/ISM)",
                    "-"
                )

                col1, col2 = st.columns(2)

                with col1:

                    st.metric(
                        "Curso",
                        curso
                    )

                    st.metric(
                        "Nivel sugerido",
                        nivel
                    )

                with col2:

                    st.metric(
                        "Tipo de grupo",
                        tipo_grupo
                    )

                st.info(resultado)

                with st.expander("Ver respuestas completas"):

                    st.dataframe(
                        response_result,
                        use_container_width=True
                    )
            # ---------------------
            # GRADUATES
            # ---------------------

            bo = caso.get(
                "Link al Back Office del estudiante",
                ""
            )

            bo = str(bo).strip()

            if bo:

                graduate_result = graduates_df[
                    graduates_df[
                        "BO del estudiante"
                    ]
                    .astype(str)
                    .str.strip()
                    == bo
                ]

                if not graduate_result.empty:

                    st.divider()

                    st.subheader(
                        "🎓 Información Graduates"
                    )

                    st.dataframe(
                        graduate_result,
                        use_container_width=True
                    )
