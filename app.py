import html
import io
import re
import urllib.parse
from datetime import datetime, timedelta

import pandas as pd
import psycopg2
import qrcode
import streamlit as st

st.set_page_config(page_title="Salón Luz - Mini ERP", page_icon="✂️", layout="wide")

st.markdown(
    """
<style>
/* Espaciado general */
.block-container {
    padding-top: 1.8rem;
    padding-bottom: 2.5rem;
}

/* Títulos de sección consistentes con Power BI */
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3 {
    color: #3E626C;
    font-weight: 700;
}
[data-testid="stMarkdownContainer"] h4 {
    color: #1F2D33;
    font-weight: 700;
}

/* Banner principal (espejo del Power BI) */
.salon-banner {
    background-color: #3E626C;
    border-top: 4px solid #D4A843;
    border-bottom: 4px solid #D4A843;
    border-radius: 6px;
    padding: 18px 24px;
    text-align: center;
    margin-bottom: 18px;
    box-shadow: 0 3px 8px rgba(31, 45, 51, 0.12);
}
[data-testid="stMarkdownContainer"] .salon-banner h1 {
    color: #FFFFFF;
    font-size: 26px;
    font-weight: 700;
    margin: 0;
    letter-spacing: 0.4px;
}
[data-testid="stMarkdownContainer"] .salon-banner p {
    color: #E6ECEE;
    font-size: 13px;
    margin: 4px 0 0 0;
}

/* Barra lateral */
section[data-testid="stSidebar"] {
    border-right: 1px solid #D6DCE0;
}
.sidebar-brand {
    text-align: center;
    padding: 4px 0 12px 0;
    border-bottom: 2px solid #D4A843;
    margin-bottom: 14px;
}
.sidebar-brand-title {
    color: #3E626C;
    font-size: 20px;
    font-weight: 800;
    letter-spacing: 1px;
}
.sidebar-brand-sub {
    color: #5C6B73;
    font-size: 11px;
    margin-top: 2px;
}
.role-card {
    background-color: #F8FAFB;
    border: 1px solid #D6DCE0;
    border-left-width: 4px;
    border-left-style: solid;
    border-radius: 6px;
    padding: 10px 12px;
    margin-bottom: 12px;
}
.role-label {
    color: #5C6B73;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.4px;
}
.role-name {
    color: #1F2D33;
    font-size: 15px;
    font-weight: 700;
    margin-top: 2px;
}

/* Tarjetas blancas para expanders y formularios */
div[data-testid="stExpander"] {
    background-color: #FFFFFF;
    border-radius: 8px;
    box-shadow: 0 2px 6px rgba(31, 45, 51, 0.06);
}
div[data-testid="stExpander"] details {
    background-color: #FFFFFF;
    border: 1px solid #D6DCE0;
    border-radius: 8px;
}
section[data-testid="stSidebar"] div[data-testid="stExpander"] {
    box-shadow: none;
}
div[data-testid="stForm"] {
    background-color: #FFFFFF;
    border: 1px solid #D6DCE0;
    border-radius: 8px;
    padding: 20px;
    box-shadow: 0 2px 6px rgba(31, 45, 51, 0.06);
}
/* Evita doble borde cuando el formulario va dentro de un expander */
div[data-testid="stExpander"] div[data-testid="stForm"] {
    border: none;
    box-shadow: none;
    padding: 4px 0 0 0;
}

/* Tarjetas blancas solo para las filas de citas pendientes */
div[data-testid="stVerticalBlockBorderWrapper"]:has(> div > div[data-testid="stVerticalBlock"] > div[data-testid="stElementContainer"] > div[data-testid="stMarkdown"] > div[data-testid="stMarkdownContainer"] > .cita-card-hook),
div[data-testid="stVerticalBlockBorderWrapper"]:has(> div > div[data-testid="stVerticalBlock"] > div.element-container > div.stMarkdown > div[data-testid="stMarkdownContainer"] > .cita-card-hook) {
    background-color: #FFFFFF;
    border: 1px solid #D6DCE0;
    border-radius: 8px;
    box-shadow: 0 2px 6px rgba(31, 45, 51, 0.06);
}
div[data-testid="stVerticalBlock"]:has(> div[data-testid="stElementContainer"] > div[data-testid="stMarkdown"] > div[data-testid="stMarkdownContainer"] > .cita-card-hook) {
    background-color: #FFFFFF;
    border-radius: 8px;
}
div[data-testid="stElementContainer"]:has(> div[data-testid="stMarkdown"] > div[data-testid="stMarkdownContainer"] > .cita-card-hook),
div.element-container:has(> div.stMarkdown > div[data-testid="stMarkdownContainer"] > .cita-card-hook) {
    display: none;
}
.cita-info-box {
    border-left: 4px solid #D4A843;
    padding: 2px 0 2px 12px;
}
.cita-badge-pendiente {
    display: inline-block;
    background-color: #FBF5E6;
    color: #9A7214;
    border: 1px solid #EBD6A0;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 600;
    padding: 1px 8px;
    margin-left: 6px;
    vertical-align: middle;
}

/* Tarjetas KPI */
div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #D6DCE0;
    border-top: 4px solid #3E626C;
    border-radius: 8px;
    padding: 16px;
    box-shadow: 0 2px 6px rgba(31, 45, 51, 0.06);
    text-align: center;
}
div[data-testid="stMetricLabel"] {
    justify-content: center;
    color: #5C6B73;
    font-weight: 600;
}
div[data-testid="stMetricValue"] {
    color: #1F2D33;
    font-weight: 700;
}
div[data-testid="stMetricDelta"] {
    justify-content: center;
}

/* Tablas con marco suave */
div[data-testid="stDataFrame"] {
    background-color: #FFFFFF;
    border: 1px solid #D6DCE0;
    border-radius: 8px;
    padding: 4px;
    box-shadow: 0 2px 6px rgba(31, 45, 51, 0.05);
}

/* Campos con fondo suave dentro de tarjetas blancas */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div,
div[data-baseweb="textarea"] > div {
    background-color: #F8FAFB;
    border-color: #CBD4D9;
    border-radius: 6px;
}

/* Botones y enlaces principales */
div[data-testid="stFormSubmitButton"] button,
button[kind="primary"],
button[data-testid="stBaseButton-primary"],
a[data-testid="stBaseLinkButton-primary"] {
    background-color: #3E626C;
    color: #FFFFFF;
    border: none;
    border-radius: 6px;
    font-weight: 600;
    text-decoration: none;
}
div[data-testid="stFormSubmitButton"] button p,
button[kind="primary"] p,
button[data-testid="stBaseButton-primary"] p,
a[data-testid="stBaseLinkButton-primary"] p {
    color: #FFFFFF;
    font-weight: 600;
}
div[data-testid="stFormSubmitButton"] button:hover,
button[kind="primary"]:hover,
button[data-testid="stBaseButton-primary"]:hover,
a[data-testid="stBaseLinkButton-primary"]:hover {
    background-color: #2F4D55;
    color: #FFFFFF;
    border: none;
}

/* Botones y enlaces secundarios */
button[kind="secondary"],
button[data-testid="stBaseButton-secondary"],
a[data-testid="stBaseLinkButton-secondary"] {
    background-color: #FFFFFF;
    color: #1F2D33;
    border: 1px solid #D6DCE0;
    border-radius: 6px;
    text-decoration: none;
}
button[kind="secondary"]:hover,
button[data-testid="stBaseButton-secondary"]:hover,
a[data-testid="stBaseLinkButton-secondary"]:hover {
    border-color: #3E626C;
    color: #3E626C;
}

/* Pestañas */
button[data-baseweb="tab"] p {
    font-size: 14px;
    font-weight: 600;
}
button[data-baseweb="tab"][aria-selected="true"] p {
    color: #3E626C;
}
div[data-baseweb="tab-highlight"] {
    background-color: #3E626C;
}
hr {
    margin: 1.2rem 0;
    border-color: #D6DCE0;
}
</style>
""",
    unsafe_allow_html=True,
)

# --- CONFIGURACIÓN GENERAL ---
APP_URL = "https://salon-luz-sig.streamlit.app/"
DB_URI = "postgresql://postgres.couvhlpyufqbhaczqoto:AdminSalonLuz2026!@aws-1-us-east-1.pooler.supabase.com:5432/postgres"


def conectar():
    return psycopg2.connect(DB_URI)


def generar_qr(url: str) -> bytes:
    img = qrcode.make(url)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def limpiar_telefono_pe(telefono: str) -> str:
    digitos = re.sub(r"\D", "", str(telefono or ""))
    if len(digitos) == 9:
        return "51" + digitos
    return digitos


def crear_link_whatsapp(telefono: str, cliente: str, servicio: str, estilista: str, fecha_hora_str: str) -> str:
    num = limpiar_telefono_pe(telefono)
    mensaje = (
        f"Hola {cliente}, te confirmamos tu cita en Salón Luz ✨\n"
        f"• Servicio: {servicio}\n"
        f"• Estilista: {estilista}\n"
        f"• Fecha y hora: {fecha_hora_str}\n"
        f"¡Te esperamos!"
    )
    texto_codificado = urllib.parse.quote(mensaje)
    return f"https://wa.me/{num}?text={texto_codificado}"


def convertir_excel(df: pd.DataFrame) -> bytes:
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Reporte_SalonLuz")
    return output.getvalue()


def ahora_peru() -> datetime:
    return datetime.utcnow() - timedelta(hours=5)


def estilo_estado_cita(serie: pd.Series):
    colores = {
        "Atendida": "color: #2E6F5E; background-color: #EAF4F1; font-weight: 600;",
        "Pendiente": "color: #9A7214; background-color: #FBF5E6; font-weight: 600;",
        "Cancelada": "color: #A63429; background-color: #FCECEB; font-weight: 600;",
    }
    return [colores.get(str(v), "") for v in serie]


def estilo_estado_stock(serie: pd.Series):
    estilos = []
    for v in serie:
        if "CRÍTICO" in str(v):
            estilos.append("color: #A63429; background-color: #FCECEB; font-weight: 600;")
        else:
            estilos.append("color: #2E6F5E; background-color: #EAF4F1; font-weight: 600;")
    return estilos


# --- ESTADOS DE SESIÓN ---
if "logeado" not in st.session_state:
    st.session_state.logeado = False
    st.session_state.rol = ""
if "cita_a_cobrar" not in st.session_state:
    st.session_state.cita_a_cobrar = None

# ==========================================================
# 1. SISTEMA DE LOGIN Y ROLES
# ==========================================================
if not st.session_state.logeado:
    st.markdown('<div style="height: 36px;"></div>', unsafe_allow_html=True)
    col_izq, col_centro, col_der = st.columns([1.2, 1.8, 1.2])
    with col_centro:
        st.markdown(
            '<div class="salon-banner">'
            '<h1>SALÓN LUZ</h1>'
            '<p>Acceso Seguro &bull; Sistema Gerencial en la Nube (Supabase)</p>'
            '</div>',
            unsafe_allow_html=True,
        )

        with st.form("login_form"):
            st.markdown("#### 🔒 Iniciar sesión")
            usuario = st.selectbox("Usuario", ["Cajera", "Administradora"])
            clave = st.text_input("Contraseña", type="password", placeholder="Ingresa tu contraseña")
            submit_login = st.form_submit_button("Ingresar", use_container_width=True)

            if submit_login:
                if usuario == "Cajera" and clave == "caja123":
                    st.session_state.logeado = True
                    st.session_state.rol = "Cajera"
                    st.rerun()
                elif usuario == "Administradora" and clave == "admin123":
                    st.session_state.logeado = True
                    st.session_state.rol = "Administradora"
                    st.rerun()
                else:
                    st.error("❌ Contraseña incorrecta.")

# ==========================================================
# 2. SISTEMA PRINCIPAL (MINI-ERP)
# ==========================================================
else:
    # --- BARRA LATERAL ---
    st.sidebar.markdown(
        '<div class="sidebar-brand">'
        '<div class="sidebar-brand-title">SALÓN LUZ</div>'
        '<div class="sidebar-brand-sub">Panel de Control &bull; SIG</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    borde_rol = "#D4A843" if st.session_state.rol == "Administradora" else "#3E626C"
    rol_html = html.escape(str(st.session_state.rol))
    st.sidebar.markdown(
        f'<div class="role-card" style="border-left-color: {borde_rol};">'
        '<div class="role-label">Conectado como</div>'
        f'<div class="role-name">👤 {rol_html}</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    with st.sidebar.expander("📱 Código QR en Vivo (Demo Aula)", expanded=False):
        st.image(generar_qr(APP_URL), caption="Escanea para abrir Salón Luz en tu celular", use_container_width=True)
        st.caption(f"Enlace: {APP_URL}")
        st.caption("Demo Cajera: `caja123`")

    if st.sidebar.button("Cerrar Sesión", use_container_width=True):
        st.session_state.logeado = False
        st.session_state.rol = ""
        st.session_state.cita_a_cobrar = None
        st.rerun()

    st.markdown(
        '<div class="salon-banner">'
        '<h1>SALÓN LUZ &nbsp;|&nbsp; Sistema Gerencial (Mini-ERP)</h1>'
        '<p>Operaciones en Tiempo Real &bull; POS, Agenda de Citas, Inventario y Caja</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    # Cargar catálogos base desde Supabase
    conn = conectar()
    df_colaboradores = pd.read_sql_query("SELECT * FROM colaboradores ORDER BY id_colaborador", conn)
    df_servicios = pd.read_sql_query("SELECT * FROM servicios ORDER BY id_servicio", conn)
    conn.close()

    if st.session_state.rol == "Administradora":
        tab1, tab2, tab3, tab4 = st.tabs([
            "🛒 Punto de Venta (POS)",
            "📅 Agenda de Citas",
            "📦 Logística e Inventario",
            "📊 Cierre de Caja Confidencial",
        ])
    else:
        tab1, tab2, tab3 = st.tabs([
            "🛒 Punto de Venta (POS)",
            "📅 Agenda de Citas",
            "📦 Logística e Inventario",
        ])

    # ==========================================================
    # PESTAÑA 1: PUNTO DE VENTA (POS) + DESCUENTO AUTOMÁTICO DE STOCK
    # ==========================================================
    with tab1:
        st.markdown("### 🛒 Registro Transaccional Integrado (TPS + Logística)")
        st.caption("Al registrar una venta se calcula la comisión del estilista y se descuenta automáticamente el insumo asociado.")

        cita_actual = st.session_state.cita_a_cobrar
        idx_estilista = 0
        idx_servicio = 0
        sufijo_key = "manual"

        lista_estilistas = df_colaboradores["nombre"].tolist()
        lista_servicios = df_servicios["nombre_servicio"].tolist()

        if cita_actual:
            sufijo_key = f"cita_{cita_actual['id_cita']}"
            col_aviso, col_quitar = st.columns([4, 1], vertical_alignment="center")
            with col_aviso:
                st.info(
                    f"🔔 **Cobrando Cita #{cita_actual['id_cita']}** — Clienta: **{cita_actual['cliente']}** "
                    f"(al registrar el cobro, la cita pasará automáticamente a *Atendida*)."
                )
            with col_quitar:
                if st.button("Cancelar precarga", use_container_width=True):
                    st.session_state.cita_a_cobrar = None
                    st.rerun()

            try:
                nombre_est_cita = df_colaboradores.loc[
                    df_colaboradores["id_colaborador"] == cita_actual["id_colaborador"], "nombre"
                ].values[0]
                idx_estilista = lista_estilistas.index(nombre_est_cita)
            except Exception:
                idx_estilista = 0

            try:
                nombre_serv_cita = df_servicios.loc[
                    df_servicios["id_servicio"] == cita_actual["id_servicio"], "nombre_servicio"
                ].values[0]
                idx_servicio = lista_servicios.index(nombre_serv_cita)
            except Exception:
                idx_servicio = 0

        with st.form(f"caja_form_{sufijo_key}"):
            col1, col2 = st.columns(2)
            with col1:
                estilista = st.selectbox("1. Estilista", lista_estilistas, index=idx_estilista)
                servicio = st.selectbox("2. Servicio", lista_servicios, index=idx_servicio)
            with col2:
                monto = st.number_input("3. Monto Cobrado (S/)", min_value=0.0, format="%.2f", step=10.0)
                pago = st.selectbox("4. Medio de Pago", ["Yape", "Efectivo", "Plin", "Tarjeta"])

            submit_venta = st.form_submit_button("Registrar Venta y Descontar Insumo", use_container_width=True)

        if submit_venta:
            if monto <= 0:
                st.warning("⚠️ Ingresa un monto mayor a S/ 0.00 para registrar la venta.")
            else:
                fila_colab = df_colaboradores[df_colaboradores["nombre"] == estilista].iloc[0]
                fila_serv = df_servicios[df_servicios["nombre_servicio"] == servicio].iloc[0]

                id_colab = int(fila_colab["id_colaborador"])
                porcentaje = float(fila_colab["porcentaje_acordado"])
                id_serv = int(fila_serv["id_servicio"])
                id_prod_asociado = fila_serv["id_producto_asociado"] if "id_producto_asociado" in fila_serv else None

                comision = float(monto) * porcentaje
                ganancia = float(monto) - comision

                conn = conectar()
                cursor = conn.cursor()

                # 1) Insertar venta en ventas_tps
                cursor.execute(
                    """
                    INSERT INTO ventas_tps
                    (id_colaborador, id_servicio, monto_cobrado, comision_pagada, ganancia_salon_liquida, medio_pago)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id_venta
                    """,
                    (id_colab, id_serv, float(monto), float(comision), float(ganancia), pago),
                )
                id_ticket = cursor.fetchone()[0]

                # 2) Descuento automático de inventario (integración ERP)
                info_stock = None
                if pd.notna(id_prod_asociado):
                    cursor.execute(
                        """
                        UPDATE productos_inventario
                        SET stock_actual = GREATEST(stock_actual - 1, 0)
                        WHERE id_producto = %s
                        RETURNING nombre_producto, stock_actual, stock_minimo, unidad_medida
                        """,
                        (int(id_prod_asociado),),
                    )
                    info_stock = cursor.fetchone()

                # 3) Si vino de una cita, marcarla como Atendida
                cita_atendida_id = None
                if cita_actual:
                    cursor.execute(
                        "UPDATE citas SET estado = 'Atendida' WHERE id_cita = %s",
                        (int(cita_actual["id_cita"]),),
                    )
                    cita_atendida_id = cita_actual["id_cita"]

                conn.commit()
                conn.close()

                if cita_atendida_id:
                    st.session_state.cita_a_cobrar = None
                    st.success(f"✅ Cita #{cita_atendida_id} marcada como **Atendida** y cobrada correctamente.")

                # Mostrar resultado del descuento de stock y alertas
                if info_stock:
                    nom_prod, nuevo_stock, stock_min, unidad = info_stock
                    st.info(f"📦 **Descuento automático ERP:** -1 {unidad} de **{nom_prod}** (Stock restante: {nuevo_stock}).")
                    if nuevo_stock <= stock_min:
                        st.error(
                            f"🚨 **ALERTA DE STOCK CRÍTICO:** '{nom_prod}' quedó en **{nuevo_stock} {unidad}** "
                            f"(mínimo permitido: {stock_min}). ¡Se requiere reposición urgente!"
                        )

                # Mostrar Pre-Ticket auditable
                serv_html = html.escape(str(servicio))
                est_html = html.escape(str(estilista.split(" ")[0]))
                pago_html = html.escape(str(pago))
                st.markdown(
                    '<div style="max-width:460px; margin:18px auto 0 auto; background-color:#FFFFFF; '
                    'border:1px solid #D6DCE0; border-top:5px solid #D4A843; border-radius:10px; '
                    'padding:22px 26px; box-shadow:0 4px 12px rgba(31,45,51,0.10); color:#1F2D33;">'
                    '<div style="text-align:center;">'
                    '<div style="color:#3E626C; font-size:21px; font-weight:800; letter-spacing:0.8px;">SALÓN LUZ</div>'
                    f'<div style="color:#5C6B73; font-size:12px; margin-top:2px;">Pre-Ticket Auditable N° 000-{id_ticket}</div>'
                    '</div>'
                    '<hr style="border:none; border-top:1px dashed #CBD4D9; margin:14px 0;">'
                    '<table style="width:100%; font-size:14px; border-collapse:collapse;">'
                    f'<tr><td style="padding:5px 0; color:#5C6B73;">Servicio</td><td style="padding:5px 0; text-align:right; font-weight:600;">{serv_html}</td></tr>'
                    f'<tr><td style="padding:5px 0; color:#5C6B73;">Atendido por</td><td style="padding:5px 0; text-align:right; font-weight:600;">{est_html}</td></tr>'
                    f'<tr><td style="padding:5px 0; color:#5C6B73;">Medio de pago</td><td style="padding:5px 0; text-align:right; font-weight:600;">{pago_html}</td></tr>'
                    '</table>'
                    '<hr style="border:none; border-top:1px dashed #CBD4D9; margin:14px 0;">'
                    '<div style="background-color:#E8EEF0; border-radius:6px; padding:10px 14px; text-align:center;">'
                    '<span style="color:#5C6B73; font-size:12px; font-weight:600; letter-spacing:0.5px;">TOTAL COBRADO</span>'
                    f'<div style="color:#3E626C; font-size:24px; font-weight:800;">S/ {monto:,.2f}</div>'
                    '</div>'
                    '</div>',
                    unsafe_allow_html=True,
                )

    # ==========================================================
    # PESTAÑA 2: AGENDA DE CITAS + WHATSAPP 1 CLIC + PASAR A CAJA
    # ==========================================================
    with tab2:
        st.markdown("### 📅 Reserva y Gestión de Citas")

        with st.expander("➕ Registrar Nueva Cita", expanded=True):
            with st.form("form_nueva_cita"):
                c1, c2 = st.columns(2)
                with c1:
                    cli_nombre = st.text_input("Nombre de la Clienta", placeholder="Ej: Ana García")
                    cli_tel = st.text_input("Celular WhatsApp (9 dígitos)", placeholder="Ej: 987654321")
                    cita_estilista = st.selectbox("Estilista Asignado", lista_estilistas, key="cita_est")
                with c2:
                    cita_servicio = st.selectbox("Servicio Reservado", lista_servicios, key="cita_serv")
                    hoy_pe = ahora_peru()
                    cita_fecha = st.date_input("Fecha de la Cita", value=hoy_pe.date())
                    cita_hora = st.time_input("Hora de la Cita", value=hoy_pe.replace(minute=0, second=0, microsecond=0).time())

                submit_cita = st.form_submit_button("Agendar Cita", use_container_width=True)

            if submit_cita:
                if not cli_nombre.strip():
                    st.warning("⚠️ Escribe el nombre de la clienta para registrar la cita.")
                else:
                    id_c = int(df_colaboradores.loc[df_colaboradores["nombre"] == cita_estilista, "id_colaborador"].values[0])
                    id_s = int(df_servicios.loc[df_servicios["nombre_servicio"] == cita_servicio, "id_servicio"].values[0])
                    dt_cita = datetime.combine(cita_fecha, cita_hora)

                    conn = conectar()
                    cursor = conn.cursor()
                    cursor.execute(
                        """
                        INSERT INTO citas (cliente_nombre, cliente_telefono, id_colaborador, id_servicio, fecha_hora, estado)
                        VALUES (%s, %s, %s, %s, %s, 'Pendiente')
                        """,
                        (cli_nombre.strip(), cli_tel.strip(), id_c, id_s, dt_cita),
                    )
                    conn.commit()
                    conn.close()

                    st.success(f"✅ Cita agendada para **{cli_nombre.strip()}** el **{dt_cita.strftime('%d/%m/%Y %H:%M')}**.")
                    if cli_tel.strip():
                        url_wa = crear_link_whatsapp(
                            cli_tel, cli_nombre.strip(), cita_servicio, cita_estilista, dt_cita.strftime("%d/%m/%Y a las %H:%M")
                        )
                        st.link_button("💬 Enviar Confirmación por WhatsApp Ahora", url_wa, type="primary")

        st.divider()
        st.markdown("#### 📋 Control de Agenda")

        filtro_estado = st.radio(
            "Filtrar por estado:",
            ["Pendiente", "Atendida", "Cancelada", "Todas"],
            horizontal=True,
        )

        conn = conectar()
        query_citas = """
            SELECT ci.id_cita, ci.cliente_nombre, ci.cliente_telefono,
                   ci.id_colaborador, co.nombre AS estilista,
                   ci.id_servicio, s.nombre_servicio AS servicio,
                   ci.fecha_hora, ci.estado
            FROM citas ci
            JOIN colaboradores co ON ci.id_colaborador = co.id_colaborador
            JOIN servicios s ON ci.id_servicio = s.id_servicio
            ORDER BY ci.fecha_hora ASC
        """
        df_citas = pd.read_sql_query(query_citas, conn)
        conn.close()

        if filtro_estado != "Todas":
            df_citas_vista = df_citas[df_citas["estado"] == filtro_estado]
        else:
            df_citas_vista = df_citas

        if df_citas_vista.empty:
            st.info(f"No hay citas en estado '{filtro_estado}'.")
        elif filtro_estado == "Pendiente":
            for _, row in df_citas_vista.iterrows():
                id_cita_int = int(row["id_cita"])
                fecha_fmt = pd.to_datetime(row["fecha_hora"]).strftime("%d/%m/%Y %H:%M")
                cli_html = html.escape(str(row["cliente_nombre"]))
                tel_html = html.escape(str(row["cliente_telefono"])) if row["cliente_telefono"] else "Sin teléfono"
                serv_html = html.escape(str(row["servicio"]))
                est_html = html.escape(str(row["estilista"]))

                with st.container(border=True):
                    st.markdown('<div class="cita-card-hook"></div>', unsafe_allow_html=True)
                    col_info, col_wa, col_cobrar, col_cancel = st.columns([3.5, 1.25, 1.45, 1.1], vertical_alignment="center")
                    with col_info:
                        st.markdown(
                            '<div class="cita-info-box">'
                            f'<div style="color:#1F2D33; font-size:15px;"><b>#{id_cita_int} — {cli_html}</b> '
                            f'<span style="color:#5C6B73; font-size:13px;">({tel_html})</span>'
                            '<span class="cita-badge-pendiente">Pendiente</span></div>'
                            f'<div style="color:#5C6B73; font-size:13px; margin-top:4px;">'
                            f'✂️ {serv_html} &nbsp;|&nbsp; 👤 {est_html} &nbsp;|&nbsp; 🕒 {fecha_fmt}</div>'
                            '</div>',
                            unsafe_allow_html=True,
                        )
                    with col_wa:
                        if row["cliente_telefono"]:
                            link = crear_link_whatsapp(
                                row["cliente_telefono"], row["cliente_nombre"], row["servicio"], row["estilista"], fecha_fmt
                            )
                            st.link_button("💬 WhatsApp", link, use_container_width=True)
                    with col_cobrar:
                        if st.button("💳 Pasar a Caja", key=f"cobrar_{id_cita_int}", type="primary", use_container_width=True):
                            st.session_state.cita_a_cobrar = {
                                "id_cita": id_cita_int,
                                "cliente": row["cliente_nombre"],
                                "id_colaborador": int(row["id_colaborador"]),
                                "id_servicio": int(row["id_servicio"]),
                            }
                            st.toast("✅ Cita enviada al Punto de Venta (POS). Abre la primera pestaña para cobrar.")
                            st.rerun()
                    with col_cancel:
                        if st.button("❌ Cancelar", key=f"cancel_{id_cita_int}", use_container_width=True):
                            conn = conectar()
                            cur = conn.cursor()
                            cur.execute("UPDATE citas SET estado = 'Cancelada' WHERE id_cita = %s", (id_cita_int,))
                            conn.commit()
                            conn.close()
                            st.rerun()
        else:
            df_tabla_citas = df_citas_vista[["id_cita", "cliente_nombre", "cliente_telefono", "servicio", "estilista", "fecha_hora", "estado"]].copy()
            df_tabla_citas["fecha_hora"] = pd.to_datetime(df_tabla_citas["fecha_hora"]).dt.strftime("%d/%m/%Y %H:%M")
            df_tabla_citas.columns = ["ID", "Clienta", "Teléfono", "Servicio", "Estilista", "Fecha y Hora", "Estado"]
            st.dataframe(
                df_tabla_citas.style.apply(estilo_estado_cita, subset=["Estado"]),
                use_container_width=True,
                hide_index=True,
            )

    # ==========================================================
    # PESTAÑA 3: LOGÍSTICA E INVENTARIO DE INSUMOS
    # ==========================================================
    with tab3:
        st.markdown("### 📦 Control Logístico de Stock e Insumos")

        conn = conectar()
        df_inv = pd.read_sql_query("SELECT * FROM productos_inventario ORDER BY id_producto", conn)
        conn.close()

        criticos = df_inv[df_inv["stock_actual"] <= df_inv["stock_minimo"]]
        valor_total = (df_inv["stock_actual"] * df_inv["costo_unitario"]).sum()

        k1, k2, k3 = st.columns(3)
        k1.metric("Total Insumos Registrados", len(df_inv))
        k2.metric("Insumos en Alerta Crítica", len(criticos), delta="-Reponer" if len(criticos) > 0 else "Óptimo", delta_color="inverse")
        k3.metric("Valorización de Inventario", f"S/ {valor_total:,.2f}")

        st.markdown('<div style="height: 10px;"></div>', unsafe_allow_html=True)

        if not criticos.empty:
            nombres_crit = ", ".join(criticos["nombre_producto"].tolist())
            st.error(f"🚨 **Productos por debajo o igual al stock mínimo:** {nombres_crit}")

        df_inv_mostrar = df_inv.copy()
        df_inv_mostrar["Estado"] = df_inv_mostrar.apply(
            lambda r: "CRÍTICO - REPONER" if r["stock_actual"] <= r["stock_minimo"] else "ÓPTIMO",
            axis=1,
        )
        df_inv_mostrar = df_inv_mostrar[
            ["id_producto", "nombre_producto", "categoria", "stock_actual", "stock_minimo", "unidad_medida", "costo_unitario", "Estado"]
        ]
        df_inv_mostrar.columns = ["ID", "Producto", "Categoría", "Stock Actual", "Stock Mínimo", "Unidad", "Costo Unit. (S/)", "Estado"]
        st.dataframe(
            df_inv_mostrar.style.apply(estilo_estado_stock, subset=["Estado"]).format({"Costo Unit. (S/)": "S/ {:,.2f}"}, na_rep="-"),
            use_container_width=True,
            hide_index=True,
        )

        st.divider()
        st.markdown("#### 🔄 Registrar Movimiento de Stock (Reposición / Ajuste)")

        with st.form("form_stock"):
            s1, s2, s3 = st.columns(3)
            with s1:
                prod_sel = st.selectbox("Producto", df_inv["nombre_producto"].tolist())
            with s2:
                tipo_mov = st.selectbox("Tipo de Movimiento", ["➕ Ingreso / Reposición", "➖ Salida / Consumo Manual"])
            with s3:
                cant_mov = st.number_input("Cantidad", min_value=1, step=1, value=5)

            submit_stock = st.form_submit_button("Actualizar Inventario", use_container_width=True)

        if submit_stock:
            id_p = int(df_inv.loc[df_inv["nombre_producto"] == prod_sel, "id_producto"].values[0])
            conn = conectar()
            cur = conn.cursor()
            if tipo_mov.startswith("➕"):
                cur.execute(
                    "UPDATE productos_inventario SET stock_actual = stock_actual + %s WHERE id_producto = %s",
                    (int(cant_mov), id_p),
                )
            else:
                cur.execute(
                    "UPDATE productos_inventario SET stock_actual = GREATEST(stock_actual - %s, 0) WHERE id_producto = %s",
                    (int(cant_mov), id_p),
                )
            conn.commit()
            conn.close()
            st.success(f"✅ Stock actualizado para **{prod_sel}**.")
            st.rerun()

    # ==========================================================
    # PESTAÑA 4: CIERRE DE CAJA CONFIDENCIAL + EXPORTACIÓN EXCEL/CSV
    # ==========================================================
    if st.session_state.rol == "Administradora":
        with tab4:
            st.markdown("### 📈 Cierre de Caja Diario (Hora Perú)")
            conn = conectar()

            query_general = """
                SELECT SUM(monto_cobrado) AS ingresos_totales,
                       SUM(comision_pagada) AS pago_estilistas,
                       SUM(ganancia_salon_liquida) AS ganancia_salon
                FROM ventas_tps
                WHERE (fecha - INTERVAL '5 hours')::date = (CURRENT_TIMESTAMP - INTERVAL '5 hours')::date
            """
            df_general = pd.read_sql_query(query_general, conn)

            if df_general["ingresos_totales"][0] is not None:
                col_a, col_b, col_c = st.columns(3)
                col_a.metric("Ingresos Totales (Hoy)", f"S/ {df_general['ingresos_totales'][0]:,.2f}")
                col_b.metric("A Pagar a Estilistas", f"S/ {df_general['pago_estilistas'][0]:,.2f}")
                col_c.metric("Ganancia Neta Salón", f"S/ {df_general['ganancia_salon'][0]:,.2f}")

                st.markdown('<div style="height: 10px;"></div>', unsafe_allow_html=True)
                st.markdown("#### ✂️ Comisiones a Pagar Hoy")
                query_colab = """
                    SELECT c.nombre AS estilista, COUNT(v.id_venta) AS servicios, SUM(v.comision_pagada) AS total_a_pagar
                    FROM ventas_tps v
                    JOIN colaboradores c ON v.id_colaborador = c.id_colaborador
                    WHERE (v.fecha - INTERVAL '5 hours')::date = (CURRENT_TIMESTAMP - INTERVAL '5 hours')::date
                    GROUP BY c.nombre
                """
                df_colab = pd.read_sql_query(query_colab, conn)
                df_colab.columns = ["Estilista", "Servicios", "Total a Pagar (S/)"]
                st.dataframe(
                    df_colab.style.format({"Total a Pagar (S/)": "S/ {:,.2f}"}, na_rep="-"),
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("Aún no hay ventas registradas el día de hoy.")

            st.divider()
            st.markdown("#### 📥 Auditoría Contable y Descarga de Reportes")

            query_historial = """
                SELECT v.id_venta AS "N° Ticket",
                       TO_CHAR(v.fecha - INTERVAL '5 hours', 'YYYY-MM-DD HH24:MI') AS "Fecha (Perú)",
                       c.nombre AS "Estilista",
                       s.nombre_servicio AS "Servicio",
                       v.medio_pago AS "Medio de Pago",
                       v.monto_cobrado AS "Monto (S/)",
                       v.comision_pagada AS "Comisión (S/)",
                       v.ganancia_salon_liquida AS "Ganancia Salón (S/)"
                FROM ventas_tps v
                JOIN colaboradores c ON v.id_colaborador = c.id_colaborador
                JOIN servicios s ON v.id_servicio = s.id_servicio
                ORDER BY v.fecha DESC
            """
            df_historial = pd.read_sql_query(query_historial, conn)
            conn.close()

            col_dl1, col_dl2 = st.columns(2)
            with col_dl1:
                st.download_button(
                    label="📊 Descargar Reporte Contable en Excel (.xlsx)",
                    data=convertir_excel(df_historial),
                    file_name=f"Cierre_SalonLuz_{ahora_peru().strftime('%Y%m%d')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    type="primary",
                    use_container_width=True,
                )
            with col_dl2:
                st.download_button(
                    label="📄 Descargar Reporte en CSV (.csv)",
                    data=df_historial.to_csv(index=False).encode("utf-8-sig"),
                    file_name=f"Cierre_SalonLuz_{ahora_peru().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

            with st.expander("Ver últimas 15 transacciones registradas"):
                st.dataframe(
                    df_historial.head(15).style.format(
                        {
                            "Monto (S/)": "S/ {:,.2f}",
                            "Comisión (S/)": "S/ {:,.2f}",
                            "Ganancia Salón (S/)": "S/ {:,.2f}",
                        },
                        na_rep="-",
                    ),
                    use_container_width=True,
                    hide_index=True,
                )
