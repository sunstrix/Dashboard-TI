import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import io
import pytz
import re
import config
import drive_client
import sheets_client
import parser

# Fuso horário de Brasília (importado do config)
TZ_BR = config.TZ_BR

# ==============================================================================
# CONFIGURAÇÃO DA PÁGINA — REQ 5: ENTERPRISE DARK
# ==============================================================================
st.set_page_config(
    page_title=f"{config.NOME_EMPRESA} - {config.NOME_SISTEMA}",
    page_icon="🖥️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================================================================
# CSS CUSTOMIZADO ENTERPRISE DARK — REQ 5
# ==============================================================================
st.markdown(f"""
<style>
    /* ===== VARIÁVEIS CSS PARA CONSISTÊNCIA ===== */
    :root {{
        --fundo-app: {config.CORES['fundo_app']};
        --fundo-card: {config.CORES['fundo_card']};
        --fundo-input: {config.CORES['fundo_input']};
        --fundo-sidebar: {config.CORES['fundo_sidebar']};
        --borda: {config.CORES['borda']};
        --texto-principal: {config.CORES['texto_principal']};
        --texto-secundario: {config.CORES['texto_secundario']};
        --texto-mudo: {config.CORES['texto_mudo']};
        --primaria: {config.CORES['primaria']};
        --primaria-hover: {config.CORES['primaria_hover']};
        --primaria-fundo: {config.CORES['primaria_fundo']};
        --verde-ativo: {config.CORES['verde_ativo']};
        --verde-fundo: {config.CORES['verde_fundo']};
        --amarelo-atencao: {config.CORES['amarelo_atencao']};
        --amarelo-fundo: {config.CORES['amarelo_fundo']};
        --vermelho-critico: {config.CORES['vermelho_critico']};
        --vermelho-fundo: {config.CORES['vermelho_fundo']};
        --radius: 6px;
        --borda-fina: 1px solid var(--borda);
        --sombra: 0 2px 8px rgba(0,0,0,0.25);
        --sombra-hover: 0 4px 16px rgba(37,99,235,0.15);
    }}

    /* ===== RESET GLOBAL ===== */
    .stApp {{
        background-color: var(--fundo-app);
        color: var(--texto-principal);
    }}

    /* Remove padding extra do container principal */
    .main .block-container {{
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 100%;
    }}

    /* ===== SIDEBAR ===== */
    section[data-testid="stSidebar"] {{
        background-color: var(--fundo-sidebar);
        border-right: var(--borda-fina);
        padding-top: 1rem;
    }}
    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {{
        color: var(--primaria) !important;
    }}
    section[data-testid="stSidebar"] label {{
        color: var(--texto-secundario) !important;
        font-size: 0.85rem !important;
        font-weight: 500;
    }}
    section[data-testid="stSidebar"] .stMultiSelect div[data-baseweb="select"] > div {{
        background-color: var(--fundo-input) !important;
        border: var(--borda-fina) !important;
        border-radius: var(--radius) !important;
    }}
    section[data-testid="stSidebar"] .stTextInput input {{
        background-color: var(--fundo-input) !important;
        border: var(--borda-fina) !important;
        border-radius: var(--radius) !important;
        color: var(--texto-principal) !important;
    }}
    section[data-testid="stSidebar"] .stButton > button {{
        background-color: var(--primaria) !important;
        color: white !important;
        border: none !important;
        border-radius: var(--radius) !important;
        font-weight: 600 !important;
        width: 100% !important;
        padding: 0.6rem 1rem !important;
        transition: all 0.2s ease !important;
    }}
    section[data-testid="stSidebar"] .stButton > button:hover {{
        background-color: var(--primaria-hover) !important;
        box-shadow: var(--sombra-hover) !important;
    }}
    section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {{
        background-color: transparent !important;
        color: var(--texto-secundario) !important;
        border: var(--borda-fina) !important;
    }}
    section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {{
        background-color: var(--fundo-input) !important;
        border-color: var(--primaria) !important;
        color: var(--primaria) !important;
    }}
    section[data-testid="stSidebar"] hr {{
        border-color: var(--borda) !important;
        margin: 1rem 0 !important;
    }}
    section[data-testid="stSidebar"] .stExpander {{
        border: var(--borda-fina) !important;
        border-radius: var(--radius) !important;
        background-color: var(--fundo-card) !important;
    }}
    section[data-testid="stSidebar"] .stExpander summary {{
        color: var(--texto-principal) !important;
        font-weight: 600 !important;
    }}

    /* ===== TABS PRINCIPAIS ===== */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 4px;
        background-color: var(--fundo-card);
        border-radius: var(--radius);
        padding: 4px;
        border: var(--borda-fina);
        margin-bottom: 1.5rem;
    }}
    .stTabs [data-baseweb="tab"] {{
        background-color: transparent !important;
        color: var(--texto-secundario) !important;
        border-radius: calc(var(--radius) - 2px) !important;
        padding: 0.75rem 1.25rem !important;
        font-weight: 500 !important;
        font-size: 0.9rem !important;
        transition: all 0.2s ease !important;
        border: none !important;
    }}
    .stTabs [data-baseweb="tab"]:hover {{
        background-color: var(--fundo-input) !important;
        color: var(--texto-principal) !important;
    }}
    .stTabs [aria-selected="true"] {{
        background-color: var(--primaria) !important;
        color: white !important;
        box-shadow: var(--sombra) !important;
    }}

    /* ===== CARDS DE MÉTRICA (KPIs) ===== */
    .metric-card {{
        background-color: var(--fundo-card);
        border: var(--borda-fina);
        border-radius: var(--radius);
        padding: 1.25rem;
        text-align: center;
        box-shadow: var(--sombra);
        transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }}
    .metric-card:hover {{
        transform: translateY(-2px);
        box-shadow: var(--sombra-hover);
        border-color: var(--primaria);
    }}
    .metric-card .icon {{
        font-size: 2rem;
        margin-bottom: 0.5rem;
        line-height: 1;
    }}
    .metric-card .label {{
        color: var(--texto-secundario);
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 0.5rem;
        font-weight: 500;
    }}
    .metric-card .value {{
        color: var(--primaria);
        font-size: 2rem;
        font-weight: 700;
        line-height: 1.2;
        margin-bottom: 0.5rem;
    }}
    .metric-card .value.warning {{ color: var(--amarelo-atencao); }}
    .metric-card .value.critical {{ color: var(--vermelho-critico); }}
    .metric-card .value.ok {{ color: var(--verde-ativo); }}

    /* ===== BADGES ===== */
    .badge {{
        display: inline-flex;
        align-items: center;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 600;
        line-height: 1;
    }}
    .badge-ativo {{ background: var(--verde-fundo); color: var(--verde-ativo); border: 1px solid var(--verde-ativo); }}
    .badge-atencao {{ background: var(--amarelo-fundo); color: var(--amarelo-atencao); border: 1px solid var(--amarelo-atencao); }}
    .badge-offline {{ background: var(--vermelho-fundo); color: var(--vermelho-critico); border: 1px solid var(--vermelho-critico); }}
    .badge-divergencia {{ background: var(--amarelo-fundo); color: var(--amarelo-atencao); border: 1px solid var(--amarelo-atencao); }}
    .badge-ok {{ background: var(--verde-fundo); color: var(--verde-ativo); border: 1px solid var(--verde-ativo); }}
    .badge-primary {{ background: var(--primaria-fundo); color: var(--primaria); border: 1px solid var(--primaria); }}

    /* ===== FICHA TÉCNICA - PAINEL LATERAL DE DETALHE ===== */
    .detail-panel {{
        background-color: var(--fundo-card);
        border: var(--borda-fina);
        border-radius: var(--radius);
        padding: 1.5rem;
        margin-top: 1rem;
    }}
    .detail-section {{
        margin-bottom: 1.5rem;
        padding-bottom: 1.5rem;
        border-bottom: var(--borda-fina);
    }}
    .detail-section:last-child {{
        border-bottom: none;
        margin-bottom: 0;
        padding-bottom: 0;
    }}
    .detail-section h4 {{
        color: var(--primaria);
        font-size: 1rem;
        font-weight: 600;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }}
    .detail-row {{
        display: flex;
        gap: 1rem;
        margin-bottom: 0.5rem;
        flex-wrap: wrap;
    }}
    .detail-field {{
        flex: 1;
        min-width: 200px;
    }}
    .detail-field-label {{
        color: var(--texto-mudo);
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 0.25rem;
    }}
    .detail-field-value {{
        color: var(--texto-principal);
        font-size: 0.9rem;
        font-weight: 500;
        word-break: break-word;
    }}
    .detail-field-value a {{
        color: var(--primaria);
        text-decoration: none;
    }}
    .detail-field-value a:hover {{
        text-decoration: underline;
    }}

    /* ===== BOTÕES DE AÇÃO RÁPIDA (RUSTDESK/ANYDESK) ===== */
    .action-buttons {{
        display: flex;
        gap: 0.5rem;
        flex-wrap: wrap;
        margin-top: 0.5rem;
    }}
    .action-btn {{
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.5rem 1rem;
        border-radius: var(--radius);
        font-size: 0.85rem;
        font-weight: 600;
        text-decoration: none;
        transition: all 0.2s ease;
        border: none;
        cursor: pointer;
    }}
    .action-btn.rustdesk {{
        background: var(--verde-fundo);
        color: var(--verde-ativo);
        border: 1px solid var(--verde-ativo);
    }}
    .action-btn.rustdesk:hover {{
        background: var(--verde-ativo);
        color: white;
    }}
    .action-btn.anydesk {{
        background: var(--primaria-fundo);
        color: var(--primaria);
        border: 1px solid var(--primaria);
    }}
    .action-btn.anydesk:hover {{
        background: var(--primaria);
        color: white;
    }}
    .action-btn.copy {{
        background: var(--fundo-input);
        color: var(--texto-secundario);
        border: var(--borda-fina);
    }}
    .action-btn.copy:hover {{
        background: var(--primaria-fundo);
        color: var(--primaria);
        border-color: var(--primaria);
    }}
    .action-btn.copied {{
        background: var(--verde-ativo) !important;
        color: white !important;
        border-color: var(--verde-ativo) !important;
    }}

    /* ===== INPUTS GERAIS ===== */
    .stTextInput input,
    .stMultiSelect div[data-baseweb="select"] > div,
    .stSelectbox div[data-baseweb="select"] > div {{
        background-color: var(--fundo-input) !important;
        border: var(--borda-fina) !important;
        border-radius: var(--radius) !important;
        color: var(--texto-principal) !important;
    }}
    .stTextInput input:focus,
    .stMultiSelect div[data-baseweb="select"] > div:focus-within {{
        border-color: var(--primaria) !important;
        box-shadow: 0 0 0 2px var(--primia-fundo) !important;
    }}

    /* ===== DATAFRAME / TABELAS ===== */
    .stDataFrame {{
        background-color: var(--fundo-card) !important;
        border: var(--borda-fina) !important;
        border-radius: var(--radius) !important;
        overflow: hidden;
    }}
    .stDataFrame [data-testid="stTable"] {{
        background-color: var(--fundo-card) !important;
    }}
    /* Cabeçalho da tabela */
    .stDataFrame th {{
        background-color: var(--fundo-input) !important;
        color: var(--texto-secundario) !important;
        font-weight: 600 !important;
        font-size: 0.8rem !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        border-bottom: var(--borda-fina) !important;
    }}
    .stDataFrame td {{
        border-bottom: 1px solid rgba(37, 42, 52, 0.5) !important;
        font-size: 0.85rem !important;
    }}
    .stDataFrame tr:hover td {{
        background-color: rgba(37, 99, 235, 0.05) !important;
    }}

    /* ===== EXPANDERS ===== */
    .stExpander {{
        border: var(--borda-fina) !important;
        border-radius: var(--radius) !important;
        background-color: var(--fundo-card) !important;
    }}
    .stExpander summary {{
        color: var(--texto-principal) !important;
        font-weight: 600 !important;
    }}
    .stExpander summary:hover {{
        color: var(--primaria) !important;
    }}

    /* ===== ALERTAS E MENSAGENS ===== */
    .stAlert {{
        border-radius: var(--radius) !important;
        border: var(--borda-fina) !important;
    }}
    .stAlert[data-baseweb="notification"] {{
        background-color: var(--fundo-card) !important;
    }}

    /* ===== SCROLLBAR PERSONALIZADA ===== */
    ::-webkit-scrollbar {{
        width: 8px;
        height: 8px;
    }}
    ::-webkit-scrollbar-track {{
        background: var(--fundo-app);
    }}
    ::-webkit-scrollbar-thumb {{
        background: var(--borda);
        border-radius: 4px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
        background: var(--texto-mudo);
    }}

    /* ===== ANIMAÇÕES ===== */
    @keyframes fadeIn {{
        from {{ opacity: 0; transform: translateY(8px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}
    .stTabs [data-baseweb="tab-panel"] {{
        animation: fadeIn 0.3s ease;
    }}

    /* ===== TIMESTAMP GLOBAL ===== */
    .timestamp-global {{
        color: var(--texto-secundario);
        font-size: 0.85rem;
        font-style: italic;
        margin-bottom: 1.5rem;
        padding: 0.75rem 1rem;
        background-color: var(--fundo-card);
        border-radius: var(--radius);
        border-left: 3px solid var(--primaria);
        display: inline-block;
    }}

    /* ===== DIVIDER ===== */
    hr {{
        border: none !important;
        border-top: var(--borda-fina) !important;
        margin: 1.5rem 0 !important;
    }}

    /* ===== RESPONSIVO ===== */
    @media (max-width: 1200px) {{
        .metric-card .value {{ font-size: 1.75rem; }}
        .detail-row {{ flex-direction: column; gap: 0.5rem; }}
        .detail-field {{ min-width: 100%; }}
    }}
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# FUNÇÕES UTILITÁRIAS
# ==============================================================================
def apply_dashboard_theme(fig):
    fig.update_layout(config.PLOTLY_TEMPLATE_CONFIG['layout'])
    return fig

def get_status_badge(valor, label=""):
    thresholds = config.THRESHOLDS_BADGES
    if valor < thresholds['verde']:
        cor = config.CORES_BADGES['verde']
    elif valor <= thresholds['amarelo']:
        cor = config.CORES_BADGES['amarelo']
    else:
        cor = config.CORES_BADGES['vermelho']
    return f"""
    <span style="
        background-color: {cor['fundo']};
        color: {cor['texto']};
        border: 1px solid {cor['borda']};
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 0.85em;
        font-weight: bold;
        display: inline-block;
        margin-top: 8px;
    ">{label} {valor}</span>
    """

def render_metric_card(titulo, valor, icone=None, badge_valor=None, badge_label="", valor_classe=""):
    if icone is None:
        icone = config.ICONES_KPI.get('default', '📊')
    badge_html = ""
    if badge_valor is not None:
        badge_html = get_status_badge(badge_valor, badge_label)
    classe_valor = f" {valor_classe}" if valor_classe else ""
    return f"""
    <div class="metric-card">
        <div class="icon">{icone}</div>
        <div class="label">{titulo}</div>
        <div class="value{classe_valor}">{valor}</div>
        {badge_html}
    </div>
    """

def safe_load_data(loader_func, data_name, *args, **kwargs):
    try:
        with st.spinner(f"🔄 Carregando {data_name}..."):
            resultado = loader_func(*args, **kwargs)
        return resultado, None
    except Exception as e:
        st.error(f"❌ Erro ao carregar {data_name}: {str(e)}")
        st.warning("💡 Verifique sua conexão com a internet e as credenciais no arquivo .env")
        return None, str(e)

def sanitizar_para_excel(df):
    if df is None or df.empty:
        return df
    df_limpo = df.copy()
    illegal_char_regex = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]')
    for col in df_limpo.columns:
        if df_limpo[col].dtype == 'object':
            df_limpo[col] = df_limpo[col].apply(
                lambda x: illegal_char_regex.sub('', str(x)) if pd.notna(x) and isinstance(x, str) else x
            )
    return df_limpo

def _garantir_session(key, valor_padrao):
    if key not in st.session_state:
        st.session_state[key] = valor_padrao

def criar_botoes_exportacao(df_display, prefixo_nome, sheet_name, chave_unico):
    col_exp1, col_exp2, _ = st.columns([1, 1, 4])
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    with col_exp1:
        csv = df_display.to_csv(index=False, sep=';', decimal=',').encode('utf-8-sig')
        st.download_button(
            label="📄 Baixar CSV",
            data=csv,
            file_name=f"{prefixo_nome}_{timestamp}.csv",
            mime="text/csv",
            key=f"csv_{chave_unico}"
        )
    with col_exp2:
        df_display_limpo = sanitizar_para_excel(df_display)
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df_display_limpo.to_excel(writer, index=False, sheet_name=sheet_name)
        excel_data = output.getvalue()
        st.download_button(
            label="📊 Baixar Excel",
            data=excel_data,
            file_name=f"{prefixo_nome}_{timestamp}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key=f"excel_{chave_unico}"
        )

# ==============================================================================
# FUNÇÃO AUXILIAR: CÁLCULO DE DIAS SEM SNAPSHOT
# ==============================================================================
def calcular_dias_sem_snapshot(data_snapshot):
    """
    Calcula dias entre data_snapshot e agora (Horário de Brasília).
    Aceita pd.Timestamp, datetime.datetime (com ou sem tz), None, pd.NaT.
    Retorna int (dias) ou 9999 para datas inválidas/ausentes.
    """
    if data_snapshot is None or (isinstance(data_snapshot, float) and pd.isna(data_snapshot)):
        return 9999
    if hasattr(data_snapshot, 'tz') and data_snapshot.tz is not None:
        # pd.Timestamp ou datetime com tz
        dt = pd.Timestamp(data_snapshot)
        if dt.tz is None:
            dt = dt.tz_localize(TZ_BR)
        elif str(dt.tz) != str(TZ_BR):
            dt = dt.tz_convert(TZ_BR)
    else:
        # datetime naive ou pd.Timestamp sem tz
        dt = pd.Timestamp(data_snapshot)
        if dt.tz is None:
            dt = dt.tz_localize(TZ_BR)
        elif str(dt.tz) != str(TZ_BR):
            dt = dt.tz_convert(TZ_BR)
    
    if pd.isna(dt):
        return 9999
    
    agora = pd.Timestamp.now(tz=TZ_BR)
    diff = agora - dt
    return int(diff.total_seconds() / 86400)

# ==============================================================================
# CACHE DE PROCESSAMENTO (MELHORIA 7)
# ==============================================================================
@st.cache_data(ttl=config.CACHE_TTL_CURTO, show_spinner=False)
def _processar_snapshots_cached(snapshots_brutos):
    if not snapshots_brutos:
        return pd.DataFrame(), [], pd.DataFrame(), pd.DataFrame(), pd.DataFrame()
    df_inv, log_dup = parser.processar_todos_snapshots(snapshots_brutos)
    df_mon, df_imp, df_pos = parser.processar_perifericos(snapshots_brutos)
    return df_inv, log_dup, df_mon, df_imp, df_pos

@st.cache_data(ttl=config.CACHE_TTL_CURTO, show_spinner=False)
def _processar_gb_cached(df_gb_bruto):
    if df_gb_bruto.empty:
        return pd.DataFrame()
    return parser.processar_planilha_gb(df_gb_bruto)

@st.cache_data(ttl=config.CACHE_TTL_CURTO, show_spinner=False)
def _processar_celulares_cached(df_cel_bruto):
    if df_cel_bruto.empty:
        return pd.DataFrame()
    return parser.processar_planilha_celulares(df_cel_bruto)

# ==============================================================================
# CARREGAMENTO DOS DADOS
# ==============================================================================
snapshots_brutos, erro_drive = safe_load_data(
    drive_client.carregar_snapshots_drive,
    "Snapshots do Google Drive"
)
if erro_drive:
    snapshots_brutos = []

# Processamento com cache
df_inventario, log_duplicatas, df_monitores, df_impressoras, df_pos = _processar_snapshots_cached(snapshots_brutos)

# Normalização defensiva de strings
if not df_inventario.empty:
    for _col_norm in ['Local', 'Usuario', 'Windows', 'Nome_Computador', 'Modelo_Sistema', 'Processador', 'RustDesk', 'AnyDesk', 'TeamViewer']:
        if _col_norm in df_inventario.columns:
            df_inventario[_col_norm] = df_inventario[_col_norm].astype(str).str.strip()

# Inventário GB (Sheets)
df_gb_bruto, erro_gb = safe_load_data(
    sheets_client.carregar_planilha_gb,
    "Planilha GB (Google Sheets)"
)
df_gb = _processar_gb_cached(df_gb_bruto if df_gb_bruto is not None else pd.DataFrame())

# Celulares Administrativos (Sheets)
df_celulares_bruto, erro_cel = safe_load_data(
    sheets_client.carregar_planilha_celulares,
    "Planilha de Celulares (Google Sheets)"
)
df_celulares = _processar_celulares_cached(df_celulares_bruto if df_celulares_bruto is not None else pd.DataFrame())

# ==============================================================================
# SESSION STATE PARA FILTROS E ESTAÇÃO SELECIONADA
# ==============================================================================
# Filtros - Inventário Administrativo
_garantir_session("filtro_local_admin", None)
_garantir_session("filtro_usuario_admin", None)
_garantir_session("filtro_windows_admin", None)
_garantir_session("filtro_saude_admin", None)
_garantir_session("filtro_divergencia_admin", None)
_garantir_session("filtro_processador_admin", "")
_garantir_session("busca_geral_admin", "")
# Filtros - Monitores
_garantir_session("filtro_local_mon", None)
_garantir_session("busca_mon", "")
# Filtros - Impressoras
_garantir_session("filtro_local_imp", None)
_garantir_session("filtro_tipo_imp", None)
_garantir_session("busca_imp", "")
# Filtros - POS
_garantir_session("filtro_local_pos", None)
_garantir_session("busca_pos", "")
# Filtros - Divergências & Saúde
_garantir_session("filtro_local_div", None)
_garantir_session("filtro_saude_div", None)
_garantir_session("filtro_divergencia_div", None)
# Filtros - Computadores Boticário (Inventário GB)
_garantir_session("filtro_local_gb", None)
_garantir_session("filtro_tipo_gb", None)
_garantir_session("filtro_status_gb", None)
_garantir_session("busca_gb", "")
# Filtros - Celulares Administrativos
_garantir_session("filtro_local_cel", None)
_garantir_session("filtro_politica_cel", None)
_garantir_session("filtro_modelo_cel", None)
_garantir_session("filtro_status_cel", None)
_garantir_session("busca_cel", "")
# Estação selecionada para ficha técnica
_garantir_session("estacao_selecionada_id", None)

# ==============================================================================
# SIDEBAR COMPACTA — REQ 5
# ==============================================================================
with st.sidebar:
    st.markdown(f"""
    <div style="text-align: center; padding: 0.5rem 0 1rem 0; border-bottom: 1px solid {config.CORES['borda']}; margin-bottom: 1rem;">
        <div style="font-size: 1.5rem; font-weight: 700; color: {config.CORES['primaria']};">{config.NOME_EMPRESA}</div>
        <div style="font-size: 0.8rem; color: {config.CORES['texto_secundario']}; text-transform: uppercase; letter-spacing: 1px;">{config.NOME_SISTEMA}</div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🔄 Atualizar Dados (Drive + Sheets)", use_container_width=True):
        drive_client.carregar_snapshots_drive.clear()
        sheets_client.carregar_planilha_gb.clear()
        sheets_client.carregar_planilha_celulares.clear()
        _processar_snapshots_cached.clear()
        _processar_gb_cached.clear()
        _processar_celulares_cached.clear()
        st.rerun()

    st.markdown("---")
    st.markdown("### 🔍 Filtros Globais")

    # Determina opções de filtro baseado nos dados carregados
    if not df_inventario.empty:
        todos_locais = sorted(df_inventario['Local'].dropna().unique().tolist())
        todos_usuarios = sorted(df_inventario['Usuario'].dropna().unique().tolist())
        todos_windows = sorted(df_inventario['Windows'].dropna().unique().tolist())
        todas_saude = ["Ativo", "Atencao", "Offline"]
    else:
        todos_locais = config.LOCAIS_ORDENADOS
        todos_usuarios = []
        todos_windows = []
        todas_saude = ["Ativo", "Atencao", "Offline"]

    # Popula session_state na primeira renderização
    if st.session_state.filtro_local_admin is None:
        st.session_state.filtro_local_admin = todos_locais
    if st.session_state.filtro_usuario_admin is None:
        st.session_state.filtro_usuario_admin = todos_usuarios
    if st.session_state.filtro_windows_admin is None:
        st.session_state.filtro_windows_admin = todos_windows
    if st.session_state.filtro_saude_admin is None:
        st.session_state.filtro_saude_admin = todas_saude
    if st.session_state.filtro_divergencia_admin is None:
        st.session_state.filtro_divergencia_admin = [False, True]

    # Filtros essenciais
    filtro_local = st.multiselect(
        "🏪 Unidade/Loja",
        options=todos_locais,
        key="filtro_local_admin",
        help="Filtrar por loja/unidade (código BPCS + nome)"
    )

    filtro_saude = st.multiselect(
        "🚦 Semáforo de Saúde",
        options=todas_saude,
        key="filtro_saude_admin",
        help="Ativo (≤48h) · Atenção (48h-7d) · Offline (>7d ou sem data)"
    )

    filtro_divergencia = st.multiselect(
        "⚠️ Divergência Local × Hostname",
        options=[False, True],
        key="filtro_divergencia_admin",
        format_func=lambda x: "⚠️ Com divergência" if x else "✅ Sem divergência",
        help="Máquinas remanejadas entre lojas sem renomear o hostname"
    )

    filtro_windows = st.multiselect(
        "💻 Sistema Operacional",
        options=todos_windows,
        key="filtro_windows_admin"
    )

    filtro_processador = st.text_input(
        "🔧 Processador (busca parcial)",
        key="filtro_processador_admin",
        placeholder="Ex: Ryzen, Intel, i5..."
    )

    busca_geral = st.text_input(
        "🔎 Busca Global",
        key="busca_geral_admin",
        placeholder="Hostname, Serial, RustDesk, AnyDesk, TeamViewer..."
    )

    if st.button("🔄 Resetar Filtros", use_container_width=True, type="secondary"):
        st.session_state.filtro_local_admin = None
        st.session_state.filtro_usuario_admin = None
        st.session_state.filtro_windows_admin = None
        st.session_state.filtro_saude_admin = None
        st.session_state.filtro_divergencia_admin = None
        st.session_state.filtro_processador_admin = ""
        st.session_state.busca_geral_admin = ""
        st.session_state.estacao_selecionada_id = None
        st.rerun()

    st.markdown("---")
    st.caption(f"🕐 {datetime.now(pytz.timezone('America/Sao_Paulo')).strftime('%d/%m/%Y %H:%M:%S')} (BRT)")

# ==============================================================================
# TIMESTAMP GLOBAL
# ==============================================================================
st.markdown(f"""
<div class="timestamp-global">
    🕐 Última atualização: {datetime.now(pytz.timezone('America/Sao_Paulo')).strftime('%d/%m/%Y %H:%M:%S')} (Horário de Brasília)
</div>
""", unsafe_allow_html=True)

# ==============================================================================
# PREPARAÇÃO DOS DADOS FILTRADOS (BASE PARA TODAS AS ABAS)
# ==============================================================================
# Colunas esperadas que podem não existir em snapshots antigos
_col_local = 'Local' if 'Local' in df_inventario.columns else None
_col_usuario = 'Usuario' if 'Usuario' in df_inventario.columns else None
_col_windows = 'Windows' if 'Windows' in df_inventario.columns else None
_col_saude = 'saude_parque' if 'saude_parque' in df_inventario.columns else None
_col_div = 'divergencia_local' if 'divergencia_local' in df_inventario.columns else None
_col_processador = 'Processador' if 'Processador' in df_inventario.columns else None
_col_nome = 'Nome_Computador' if 'Nome_Computador' in df_inventario.columns else None
_col_id = 'ID' if 'ID' in df_inventario.columns else None
_col_rustdesk = 'RustDesk' if 'RustDesk' in df_inventario.columns else None
_col_anydesk = 'AnyDesk' if 'AnyDesk' in df_inventario.columns else None
_col_teamviewer = 'TeamViewer' if 'TeamViewer' in df_inventario.columns else None

if not df_inventario.empty:
    mask = pd.Series(True, index=df_inventario.index)
    if _col_local:
        mask &= df_inventario[_col_local].isin(filtro_local)
    if _col_usuario:
        filtro_usuarios = st.session_state.filtro_usuario_admin if st.session_state.filtro_usuario_admin else todos_usuarios
        mask &= df_inventario[_col_usuario].isin(filtro_usuarios)
    if _col_windows:
        mask &= df_inventario[_col_windows].isin(filtro_windows)
    if _col_saude:
        mask &= df_inventario[_col_saude].isin(filtro_saude)
    if _col_div:
        mask &= df_inventario[_col_div].isin(filtro_divergencia)
    
    df_base = df_inventario[mask].copy()

    if filtro_processador and _col_processador:
        filtro_proc_escaped = re.escape(filtro_processador)
        df_base = df_base[df_base[_col_processador].str.contains(filtro_proc_escaped, case=False, na=False)]

    if busca_geral:
        busca_escaped = re.escape(busca_geral)
        mask_busca = pd.Series(False, index=df_base.index)
        if _col_nome:
            mask_busca |= df_base[_col_nome].str.contains(busca_escaped, case=False, na=False)
        if _col_id:
            mask_busca |= df_base[_col_id].str.contains(busca_escaped, case=False, na=False)
        if _col_rustdesk:
            mask_busca |= df_base[_col_rustdesk].str.contains(busca_escaped, case=False, na=False)
        if _col_anydesk:
            mask_busca |= df_base[_col_anydesk].str.contains(busca_escaped, case=False, na=False)
        if _col_teamviewer:
            mask_busca |= df_base[_col_teamviewer].str.contains(busca_escaped, case=False, na=False)
        df_base = df_base[mask_busca]
else:
    df_base = pd.DataFrame()

# ==============================================================================
# ABAS PRINCIPAIS — REQ 5 REBRANDING
# ==============================================================================
tab_labels = [
    f"{config.ABAS_DASHBOARD['visao_geral_estacoes']['icone']} {config.ABAS_DASHBOARD['visao_geral_estacoes']['titulo']}",
    f"{config.ABAS_DASHBOARD['computadores_boticario']['icone']} {config.ABAS_DASHBOARD['computadores_boticario']['titulo']}",
    f"{config.ABAS_DASHBOARD['monitores']['icone']} {config.ABAS_DASHBOARD['monitores']['titulo']}",
    f"{config.ABAS_DASHBOARD['impressoras_pos']['icone']} {config.ABAS_DASHBOARD['impressoras_pos']['titulo']}",
    f"{config.ABAS_DASHBOARD['divergencias_saude']['icone']} {config.ABAS_DASHBOARD['divergencias_saude']['titulo']}",
    f"{config.ABAS_DASHBOARD['celulares_admin']['icone']} {config.ABAS_DASHBOARD['celulares_admin']['titulo']}"
]
tab_visao, tab_computadores_bot, tab_monitores, tab_impressoras_pos, tab_div_saude, tab_celulares = st.tabs(tab_labels)

# ==============================================================================
# ABA 1: VISÃO GERAL & ESTAÇÕES
# ==============================================================================
with tab_visao:
    st.title(f"{config.ABAS_DASHBOARD['visao_geral_estacoes']['icone']} {config.ABAS_DASHBOARD['visao_geral_estacoes']['titulo']}")
    st.markdown(f"*{config.ABAS_DASHBOARD['visao_geral_estacoes']['descricao']}*")
    st.markdown("---")

    # ---- KPIs SUPERIORES ----
    if not df_base.empty:
        total_estacoes = len(df_base)
        ativas_48h = len(df_base[df_base['saude_parque'] == 'Ativo'])
        atencao_offline = len(df_base[df_base['saude_parque'].isin(['Atencao', 'Offline'])])
        divergencias = len(df_base[df_base['divergencia_local'] == True])
        
        # Monitores únicos (baseado em Identificador_Unico) — exclui telas internas de notebooks por padrão
        if not df_monitores.empty and 'Identificador_Unico' in df_monitores.columns:
            df_monitores_externos = df_monitores[~df_monitores.get('is_monitor_interno_notebook', False)] if 'is_monitor_interno_notebook' in df_monitores.columns else df_monitores
            monitores_unicos = df_monitores_externos['Identificador_Unico'].nunique()
        else:
            monitores_unicos = 0
        
        # Impressoras físicas apenas
        impressoras_fisicas = len(df_impressoras[df_impressoras['Tipo_Impressora'] == 'Fisica']) if not df_impressoras.empty and 'Tipo_Impressora' in df_impressoras.columns else 0
    else:
        total_estacoes = ativas_48h = atencao_offline = divergencias = monitores_unicos = impressoras_fisicas = 0

    kpi_cols = st.columns(6)
    with kpi_cols[0]:
        st.markdown(render_metric_card("Total de Estações", total_estacoes, icone=config.ICONES_KPI.get('total_estacoes', '📊')), unsafe_allow_html=True)
    with kpi_cols[1]:
        st.markdown(render_metric_card("Ativas (≤48h)", ativas_48h, icone=config.ICONES_KPI.get('ativas_48h', '📊'), valor_classe="ok"), unsafe_allow_html=True)
    with kpi_cols[2]:
        st.markdown(render_metric_card("Atenção / Offline", atencao_offline, icone=config.ICONES_KPI.get('atencao_offline', '📊'), valor_classe="warning" if atencao_offline > 0 else "ok"), unsafe_allow_html=True)
    with kpi_cols[3]:
        st.markdown(render_metric_card("Monitores Únicos", monitores_unicos, icone=config.ICONES_KPI.get('monitores_unicos', '📊')), unsafe_allow_html=True)
    with kpi_cols[4]:
        st.markdown(render_metric_card("Impressoras Físicas", impressoras_fisicas, icone=config.ICONES_KPI.get('impressoras_fisicas', '📊')), unsafe_allow_html=True)
    with kpi_cols[5]:
        st.markdown(render_metric_card("Divergências Unidade", divergencias, icone=config.ICONES_KPI.get('divergencias_unidade', '📊'), valor_classe="warning" if divergencias > 0 else "ok"), unsafe_allow_html=True)

    st.markdown("---")

    # ---- GRÁFICOS RESUMO ----
    if not df_base.empty:
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            # Distribuição por Saúde
            saude_counts = df_base['saude_parque'].value_counts().reset_index()
            saude_counts.columns = ['Status', 'Quantidade']
            # Ordem fixa
            ordem_saude = ['Ativo', 'Atencao', 'Offline']
            saude_counts['ordem'] = saude_counts['Status'].map({s: i for i, s in enumerate(ordem_saude)})
            saude_counts = saude_counts.sort_values('ordem').drop('ordem', axis=1)
            
            cores_saude = {'Ativo': config.CORES['verde_ativo'], 'Atencao': config.CORES['amarelo_atencao'], 'Offline': config.CORES['vermelho_critico']}
            fig_saude = px.pie(
                saude_counts, values='Quantidade', names='Status',
                title='Distribuição por Saúde do Parque',
                color='Status', color_discrete_map=cores_saude,
                hole=0.5
            )
            fig_saude = apply_dashboard_theme(fig_saude)
            fig_saude.update_traces(textposition='inside', textinfo='percent+label', pull=[0.02, 0.02, 0.02])
            st.plotly_chart(fig_saude, use_container_width=True)

        with col_g2:
            # Top 10 Locais
            local_counts = df_base['Local'].value_counts().head(10).reset_index()
            local_counts.columns = ['Local', 'Quantidade']
            fig_local = px.bar(
                local_counts, x='Quantidade', y='Local', orientation='h',
                title='Top 10 Unidades com Mais Estações',
                color_discrete_sequence=[config.CORES['primaria']]
            )
            fig_local = apply_dashboard_theme(fig_local)
            fig_local.update_layout(yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig_local, use_container_width=True)

    st.markdown("---")

    # ---- TABELA DETALHADA DE ESTAÇÕES ----
    st.subheader("📋 Inventário de Estações")
    
    if df_base.empty:
        st.info("ℹ️ Nenhuma estação encontrada com os filtros aplicados.")
    else:
        # Prepara colunas de exibição - REQ 1: RustDesk e AnyDesk em destaque
        df_base['Status_Saude'] = df_base['saude_parque'].map({
            'Ativo': '🟢 Ativo',
            'Atencao': '🟡 Atenção',
            'Offline': '🔴 Offline'
        })
        df_base['Divergencia_Str'] = df_base['divergencia_local'].map({
            True: '⚠️ Sim',
            False: '✅ Não'
        })
        # RAM status
        df_base['RAM_Status'] = df_base['Memoria_RAM_GB'].apply(
            lambda x: '🔴 Erro Parsing' if x < 0 else ('⚠️ Baixa (<8GB)' if 0 < x < 8 else '✅ OK')
        )

        colunas_exibir = [
            "Status_Saude", "Divergencia_Str", "Local", "Usuario", "Nome_Computador",
            "Modelo_Sistema", "Processador", "Memoria_RAM", "RAM_Status", "Windows",
            "RustDesk", "AnyDesk", "TeamViewer", "Data_Snapshot_Str"
        ]
        
        df_display = df_base[colunas_exibir].copy()
        df_display.rename(columns={
            "Status_Saude": "Saúde",
            "Divergencia_Str": "Div. Local",
            "Usuario": "Usuário",
            "Nome_Computador": "Hostname",
            "Modelo_Sistema": "Modelo",
            "Memoria_RAM": "RAM",
            "RAM_Status": "Status RAM",
            "Data_Snapshot_Str": "Último Snapshot"
        }, inplace=True)

        # Seleção de linha para ficha técnica
        selection = st.dataframe(
            df_display,
            column_config={
                "Saúde": st.column_config.TextColumn("Saúde", width="small"),
                "Div. Local": st.column_config.TextColumn("Div.", width="small"),
                "RustDesk": st.column_config.TextColumn("RustDesk ID", width="medium", help="Clique na linha para ver botões de conexão"),
                "AnyDesk": st.column_config.TextColumn("AnyDesk ID", width="medium", help="Clique na linha para ver botões de conexão"),
                "TeamViewer": st.column_config.TextColumn("TeamViewer", width="small"),
                "Hostname": st.column_config.TextColumn("Hostname", width="medium"),
                "ID": st.column_config.TextColumn("Hardware ID", width="medium"),
            },
            hide_index=True,
            use_container_width=True,
            on_select="rerun",
            selection_mode="single-row"
        )

        # Exportação
        st.markdown("---")
        st.subheader("📥 Exportar Dados Filtrados")
        criar_botoes_exportacao(df_display, "estacoes_inventario", "Estacoes", "estacoes")

        # ---- FICHA TÉCNICA DA ESTAÇÃO SELECIONADA ----
        if selection.selection.rows:
            idx = selection.selection.rows[0]
            estacao = df_base.iloc[idx]
            st.session_state.estacao_selecionada_id = estacao['ID']
            
            st.markdown("---")
            st.subheader(f"📄 Ficha Técnica: {estacao['Nome_Computador']} ({estacao['Local']})")
            
            # Renderiza ficha técnica detalhada
            render_ficha_tecnica(estacao, df_monitores, df_impressoras, df_pos)
        else:
            st.session_state.estacao_selecionada_id = None

# ==============================================================================
# FUNÇÃO PARA RENDERIZAR FICHA TÉCNICA (DEFINIDA ANTES DO USO)
# ==============================================================================
def render_ficha_tecnica(estacao, df_monitores, df_impressoras, df_pos):
    """Renderiza painel de detalhe da estação selecionada — REQ 1, REQ 3, REQ 5"""
    id_estacao = estacao['ID']
    
    # Filtra periféricos desta estação
    monitores_est = df_monitores[df_monitores['Local'] == estacao['Local']] if not df_monitores.empty else pd.DataFrame()
    monitores_est = monitores_est[monitores_est['Usuario'] == estacao['Usuario']] if not monitores_est.empty else monitores_est
    
    impressoras_est = df_impressoras[df_impressoras['Local'] == estacao['Local']] if not df_impressoras.empty else pd.DataFrame()
    pos_est = df_pos[df_pos['Local'] == estacao['Local']] if not df_pos.empty else pd.DataFrame()

    st.markdown(f"""
    <div class="detail-panel">
        <div class="detail-section">
            <h4>🖥️ Identificação & Hardware</h4>
            <div class="detail-row">
                <div class="detail-field">
                    <div class="detail-field-label">Hostname</div>
                    <div class="detail-field-value">{estacao['Nome_Computador']}</div>
                </div>
                <div class="detail-field">
                    <div class="detail-field-label">Local</div>
                    <div class="detail-field-value">{estacao['Local']}</div>
                </div>
                <div class="detail-field">
                    <div class="detail-field-label">Usuário</div>
                    <div class="detail-field-value">{estacao['Usuario']}</div>
                </div>
            </div>
            <div class="detail-row">
                <div class="detail-field">
                    <div class="detail-field-label">Modelo do Sistema</div>
                    <div class="detail-field-value">{estacao['Modelo_Sistema']}</div>
                </div>
                <div class="detail-field">
                    <div class="detail-field-label">Processador</div>
                    <div class="detail-field-value">{estacao['Processador']}</div>
                </div>
                <div class="detail-field">
                    <div class="detail-field-label">Memória RAM</div>
                    <div class="detail-field-value">{estacao['Memoria_RAM']}</div>
                </div>
            </div>
            <div class="detail-row">
                <div class="detail-field">
                    <div class="detail-field-label">Sistema Operacional</div>
                    <div class="detail-field-value">{estacao['Windows']}</div>
                </div>
                <div class="detail-field">
                    <div class="detail-field-label">Hardware ID</div>
                    <div class="detail-field-value" style="font-family: monospace; font-size: 0.8rem;">{estacao['ID']}</div>
                </div>
                <div class="detail-field">
                    <div class="detail-field-label">Último Snapshot</div>
                    <div class="detail-field-value">{estacao['Data_Snapshot_Str']}</div>
                </div>
            </div>
        </div>

        <div class="detail-section">
            <h4>🔗 Suporte Remoto — Ações Rápidas</h4>
            <div class="detail-row">
    """, unsafe_allow_html=True)

    # Botões de ação rápida - REQ 1
    rustdesk_id = estacao.get('RustDesk', '').strip()
    anydesk_id = estacao.get('AnyDesk', '').strip()
    teamviewer_id = estacao.get('TeamViewer', '').strip()

    botoes_html = '<div class="action-buttons">'
    
    if rustdesk_id:
        botoes_html += f'''
            <a class="action-btn rustdesk" href="rustdesk://{rustdesk_id}" target="_blank" title="Conectar via RustDesk">
                🔗 RustDesk
            </a>
            <button class="action-btn copy" onclick="navigator.clipboard.writeText('{rustdesk_id}'); this.textContent='✅ Copiado!'; this.classList.add('copied'); setTimeout(()=>{{this.textContent='📋 Copiar ID'; this.classList.remove('copied');}},2000)" title="Copiar ID RustDesk">
                📋 Copiar RustDesk ID
            </button>
        '''
    
    if anydesk_id:
        botoes_html += f'''
            <a class="action-btn anydesk" href="anydesk:{anydesk_id}" target="_blank" title="Conectar via AnyDesk">
                🔗 AnyDesk
            </a>
            <button class="action-btn copy" onclick="navigator.clipboard.writeText('{anydesk_id}'); this.textContent='✅ Copiado!'; this.classList.add('copied'); setTimeout(()=>{{this.textContent='📋 Copiar ID'; this.classList.remove('copied');}},2000)" title="Copiar ID AnyDesk">
                📋 Copiar AnyDesk ID
            </button>
        '''
    
    if teamviewer_id:
        botoes_html += f'''
            <span class="detail-field-value" style="color: var(--texto-secundario); font-size: 0.85rem; padding: 0.5rem 1rem; background: var(--fundo-input); border-radius: var(--radius); border: var(--borda-fina);">
                💻 TeamViewer: {teamviewer_id}
            </span>
        '''
    
    if not rustdesk_id and not anydesk_id and not teamviewer_id:
        botoes_html += '<span class="detail-field-value" style="color: var(--texto-mudo);">Nenhum ID de suporte remoto cadastrado</span>'
    
    botoes_html += '</div></div>'
    st.markdown(botoes_html, unsafe_allow_html=True)

    # Monitores - REQ 3: mostra ID_Unico
    if not monitores_est.empty:
        st.markdown("""
        <div class="detail-section">
            <h4>🖥️ Monitores Conectados</h4>
        """, unsafe_allow_html=True)
        
        # Verifica se é notebook e se todos os monitores são telas internas
        is_notebook_est = any(mon.get('is_notebook', False) for _, mon in monitores_est.iterrows())
        monitores_externos = [mon for _, mon in monitores_est.iterrows() if not mon.get('is_monitor_interno_notebook', False)]
        monitores_internos = [mon for _, mon in monitores_est.iterrows() if mon.get('is_monitor_interno_notebook', False)]
        
        # Nota discreta se notebook só tem tela interna
        if is_notebook_est and len(monitores_externos) == 0 and len(monitores_internos) > 0:
            st.markdown("""
            <div style="margin-bottom: 1rem; padding: 0.75rem; background: var(--amarelo-fundo); border: 1px solid var(--amarelo-atencao); border-radius: var(--radius); color: var(--amarelo-atencao); font-size: 0.85rem;">
                ℹ️ <strong>Tela embutida de notebook ignorada do inventário de monitores</strong> — Este notebook possui apenas a tela interna detectada (modelo genérico + serial inválido). Monitores externos conectados seriam exibidos normalmente.
            </div>
            """, unsafe_allow_html=True)
        
        for _, mon in monitores_est.iterrows():
            id_unico = mon.get('ID_Unico_Monitor', '')
            serial = mon.get('Serial_Monitor', '')
            identificador = mon.get('Identificador_Unico', '')
            modelo = mon.get('Modelo_Monitor', '—')
            is_interno = mon.get('is_monitor_interno_notebook', False)
            badge_interno = ' <span class="badge badge-atencao" style="font-size: 0.7rem; margin-left: 0.5rem;">📱 Interna</span>' if is_interno else ''
            st.markdown(f"""
            <div class="detail-row">
                <div class="detail-field" style="flex: 2;">
                    <div class="detail-field-label">Modelo</div>
                    <div class="detail-field-value">{modelo}{badge_interno}</div>
                </div>
                <div class="detail-field">
                    <div class="detail-field-label">ID Único (Prioritário)</div>
                    <div class="detail-field-value" style="font-family: monospace; font-size: 0.8rem;">{id_unico or '—'}</div>
                </div>
                <div class="detail-field">
                    <div class="detail-field-label">Nº Série (Legado)</div>
                    <div class="detail-field-value" style="font-family: monospace; font-size: 0.8rem;">{serial or '—'}</div>
                </div>
                <div class="detail-field">
                    <div class="detail-field-label">Identificador Usado</div>
                    <div class="detail-field-value" style="font-family: monospace; font-size: 0.75rem;">{identificador}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # Impressoras - REQ 3: separa físicas/virtuais
    if not impressoras_est.empty:
        st.markdown("""
        <div class="detail-section">
            <h4>🖨️ Impressoras</h4>
        """, unsafe_allow_html=True)
        for _, imp in impressoras_est.iterrows():
            tipo = imp.get('Tipo_Impressora', 'Fisica')
            tipo_badge = "badge-ok" if tipo == 'Fisica' else "badge-atencao"
            tipo_label = "🖨️ Física" if tipo == 'Fisica' else "📄 Virtual"
            st.markdown(f"""
            <div class="detail-row">
                <div class="detail-field" style="flex: 2;">
                    <div class="detail-field-label">Nome</div>
                    <div class="detail-field-value">{imp.get('Nome_Impressora', '—')}</div>
                </div>
                <div class="detail-field">
                    <div class="detail-field-label">Modelo</div>
                    <div class="detail-field-value">{imp.get('Modelo_Impressora', '—')}</div>
                </div>
                <div class="detail-field">
                    <div class="detail-field-label">Serial</div>
                    <div class="detail-field-value" style="font-family: monospace; font-size: 0.8rem;">{imp.get('Serial_Impressora', '—')}</div>
                </div>
                <div class="detail-field">
                    <div class="detail-field-label">IP</div>
                    <div class="detail-field-value">{imp.get('IP_Impressora', '—')}</div>
                </div>
                <div class="detail-field">
                    <div class="detail-field-label">Tipo</div>
                    <div class="detail-field-value"><span class="badge {tipo_badge}">{tipo_label}</span></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # Dispositivos POS - REQ 3
    if not pos_est.empty:
        st.markdown("""
        <div class="detail-section">
            <h4>🏪 Dispositivos POS / PDV</h4>
        """, unsafe_allow_html=True)
        for _, pos in pos_est.iterrows():
            st.markdown(f"""
            <div class="detail-row">
                <div class="detail-field" style="flex: 1; min-width: 300px;">
                    <div class="detail-field-label">Dispositivo Detectado</div>
                    <div class="detail-field-value">{pos.get('Dispositivo_POS', '—')}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # Adaptadores de Rede (placeholder - dados não extraídos atualmente)
    st.markdown("""
        <div class="detail-section">
            <h4>🌐 Adaptadores de Rede</h4>
            <div class="detail-field-value" style="color: var(--texto-mudo);">
                Informação não disponível nos snapshots atuais. 
                <br><small>Requer atualização do script de coleta (Setup_CPFANI) para incluir seção [REDE].</small>
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


# ==============================================================================
# HELPER: Detecção de coluna de modelo no Inventário GB (evita colidir com Tipo_Equipamento)
# ==============================================================================
def _detectar_coluna_modelo_gb(df):
    colunas_base = {
        'local', 'codigo_bpcs', 'nome_dispositivo', 'tipo_equipamento',
        'status_garantia', 'dias_restantes', 'data_garantia_str'
    }
    return next(
        (
            col for col in df.columns
            if col.lower() not in colunas_base
            and ('modelo' in col.lower() or 'equipamento' in col.lower())
        ),
        None
    )


# ==============================================================================
# ABA 2: INVENTÁRIO GB (COMPUTADORES BOTICÁRIO)
# ==============================================================================
with tab_computadores_bot:
    st.title(f"{config.ABAS_DASHBOARD['computadores_boticario']['icone']} {config.ABAS_DASHBOARD['computadores_boticario']['titulo']}")
    st.markdown(f"*{config.ABAS_DASHBOARD['computadores_boticario']['descricao']}*")
    st.markdown("---")

    if df_gb.empty:
        st.warning("⚠️ Nenhum dado encontrado na planilha GB. Verifique o compartilhamento da planilha.")
    else:
        # Filtros dedicados do Inventário GB
        if st.session_state.filtro_local_gb is None:
            st.session_state.filtro_local_gb = sorted(df_gb['Local'].dropna().unique().tolist())
        if st.session_state.filtro_tipo_gb is None:
            st.session_state.filtro_tipo_gb = sorted(df_gb['Tipo_Equipamento'].dropna().unique().tolist())
        if st.session_state.filtro_status_gb is None:
            st.session_state.filtro_status_gb = sorted(df_gb['Status_Garantia'].dropna().unique().tolist())

        col_f1, col_f2, col_f3 = st.columns([2, 1, 1])
        with col_f1:
            filtro_local_gb = st.multiselect(
                "🏪 Local (GB)",
                options=sorted(df_gb['Local'].dropna().unique().tolist()),
                key="filtro_local_gb"
            )
        with col_f2:
            filtro_tipo_gb = st.multiselect(
                "📦 Tipo de Equipamento",
                options=sorted(df_gb['Tipo_Equipamento'].dropna().unique().tolist()),
                key="filtro_tipo_gb"
            )
        with col_f3:
            filtro_status_gb = st.multiselect(
                "🛡️ Status de Garantia",
                options=sorted(df_gb['Status_Garantia'].dropna().unique().tolist()),
                key="filtro_status_gb"
            )

        col_f4, col_f5 = st.columns([2, 1])
        with col_f4:
            busca_gb = st.text_input("🔎 Busca Rápida (GB)", key="busca_gb", placeholder="Nome, BPCS, Modelo, Serial/IMEI...")
        with col_f5:
            if st.button("🔄 Resetar Filtros (GB)", key="reset_gb", type="secondary"):
                st.session_state.filtro_local_gb = None
                st.session_state.filtro_tipo_gb = None
                st.session_state.filtro_status_gb = None
                st.session_state.busca_gb = ""
                st.rerun()

        # Aplicação dos Filtros
        df_gb_filtrado = df_gb.copy()
        if 'Local' in df_gb_filtrado.columns:
            df_gb_filtrado = df_gb_filtrado[df_gb_filtrado['Local'].isin(filtro_local_gb)].copy()
        if 'Tipo_Equipamento' in df_gb_filtrado.columns:
            df_gb_filtrado = df_gb_filtrado[df_gb_filtrado['Tipo_Equipamento'].isin(filtro_tipo_gb)].copy()
        if 'Status_Garantia' in df_gb_filtrado.columns:
            df_gb_filtrado = df_gb_filtrado[df_gb_filtrado['Status_Garantia'].isin(filtro_status_gb)].copy()
        
        if busca_gb:
            busca_escaped = re.escape(busca_gb)
            mask_busca = pd.Series(False, index=df_gb_filtrado.index)
            if 'Nome_Dispositivo' in df_gb_filtrado.columns:
                mask_busca |= df_gb_filtrado['Nome_Dispositivo'].str.contains(busca_escaped, case=False, na=False)
            if 'Codigo_BPCS' in df_gb_filtrado.columns:
                mask_busca |= df_gb_filtrado['Codigo_BPCS'].str.contains(busca_escaped, case=False, na=False)
            modelo_col = _detectar_coluna_modelo_gb(df_gb_filtrado)
            if modelo_col:
                mask_busca |= df_gb_filtrado[modelo_col].str.contains(busca_escaped, case=False, na=False)
            serial_col = next((col for col in df_gb_filtrado.columns if 'serial' in col.lower() or 'imei' in col.lower()), None)
            if serial_col:
                mask_busca |= df_gb_filtrado[serial_col].str.contains(busca_escaped, case=False, na=False)
            df_gb_filtrado = df_gb_filtrado[mask_busca]

        # CORREÇÃO: mensagem quando filtros não retornam resultados
        if df_gb_filtrado.empty:
            st.info("ℹ️ Nenhum equipamento GB encontrado com os filtros aplicados. Tente ajustar os filtros.")
        else:
            # KPIs do Inventário GB
            st.subheader("📊 Visão Geral do Inventário GB")
            col1, col2, col3, col4, col5 = st.columns(5)
            
            total_gb = len(df_gb_filtrado)
            total_celulares = len(df_gb_filtrado[df_gb_filtrado['Tipo_Equipamento'] == 'Celular'])
            total_computadores = len(df_gb_filtrado[df_gb_filtrado['Tipo_Equipamento'] == 'Computador'])
            garantia_proxima = len(df_gb_filtrado[df_gb_filtrado['Status_Garantia'] == '🟡 Próxima do Vencimento'])
            garantia_vencida = len(df_gb_filtrado[df_gb_filtrado['Status_Garantia'] == '🔴 Vencida'])
            
            # MELHORIA: Metric cards com badges para garantias
            with col1:
                st.markdown(render_metric_card("Total Equipamentos GB", total_gb, icone=config.ICONES_KPI.get('computadores', '📊')), unsafe_allow_html=True)
            with col2:
                st.markdown(render_metric_card("Celulares (GB)", total_celulares, icone=config.ICONES_KPI.get('computadores', '📊')), unsafe_allow_html=True)
            with col3:
                st.markdown(render_metric_card("Computadores (GB)", total_computadores, icone=config.ICONES_KPI.get('computadores', '📊')), unsafe_allow_html=True)
            with col4:
                st.markdown(render_metric_card("Garantia Próxima", garantia_proxima, icone=config.ICONES_KPI.get('computadores', '📊'), badge_valor=garantia_proxima, badge_label="🟡", valor_classe="warning"), unsafe_allow_html=True)
            with col5:
                st.markdown(render_metric_card("Garantia Vencida", garantia_vencida, icone=config.ICONES_KPI.get('computadores', '📊'), badge_valor=garantia_vencida, badge_label="🔴", valor_classe="critical"), unsafe_allow_html=True)
            
            st.markdown("---")
            
            # Gráficos do Inventário GB
            st.subheader("📈 Distribuição de Equipamentos GB")
            col_g1, col_g2, col_g3 = st.columns(3)
            
            with col_g1:
                if not df_gb_filtrado.empty:
                    fig_local_gb = px.bar(
                        df_gb_filtrado, x='Local', title='Equipamentos por Local',
                        color_discrete_sequence=[config.CORES['primaria']]
                    )
                    fig_local_gb = apply_dashboard_theme(fig_local_gb)
                    st.plotly_chart(fig_local_gb, use_container_width=True)
            
            with col_g2:
                if not df_gb_filtrado.empty:
                    fig_tipo_gb = px.pie(
                        df_gb_filtrado, names='Tipo_Equipamento', title='Distribuição por Tipo',
                        hole=0.4, color_discrete_sequence=[config.CORES['primaria'], config.CORES['amarelo_atencao'], config.CORES['verde_ativo']]
                    )
                    fig_tipo_gb = apply_dashboard_theme(fig_tipo_gb)
                    fig_tipo_gb.update_traces(textposition='inside', textinfo='percent+label')
                    st.plotly_chart(fig_tipo_gb, use_container_width=True)
            
            with col_g3:
                if not df_gb_filtrado.empty:
                    modelo_col = _detectar_coluna_modelo_gb(df_gb_filtrado)
                    if modelo_col:
                        top_modelos = df_gb_filtrado[modelo_col].value_counts().head(10).reset_index()
                        top_modelos.columns = ['Modelo', 'Quantidade']
                        fig_modelos = px.bar(
                            top_modelos, x='Quantidade', y='Modelo', orientation='h',
                            title='Top 10 Modelos', color_discrete_sequence=[config.CORES['verde_ativo']]
                        )
                        fig_modelos = apply_dashboard_theme(fig_modelos)
                        st.plotly_chart(fig_modelos, use_container_width=True)
            
            st.markdown("---")
            
            # Tabela Detalhada do Inventário GB
            st.subheader("📋 Inventário Detalhado GB")
            
            # Seleciona colunas para exibição - INCLUINDO Nome_Dispositivo
            colunas_gb = ['Local', 'Codigo_BPCS', 'Nome_Dispositivo', 'Tipo_Equipamento', 'Status_Garantia', 'Dias_Restantes', 'Data_Garantia_Str']
            
            # Insere coluna de modelo se existir
            modelo_col = _detectar_coluna_modelo_gb(df_gb_filtrado)
            if modelo_col:
                colunas_gb.insert(3, modelo_col)
            
            # Adiciona coluna de serial/IMEI se existir
            serial_col = next((col for col in df_gb_filtrado.columns if 'serial' in col.lower() or 'imei' in col.lower()), None)
            if serial_col:
                colunas_gb.insert(4, serial_col)
            
            df_gb_display = df_gb_filtrado[colunas_gb].copy()
            
            # Renomeia colunas para exibição
            rename_map = {
                'Codigo_BPCS': 'Código BPCS',
                'Nome_Dispositivo': 'Nome do Dispositivo',
                'Tipo_Equipamento': 'Tipo',
                'Status_Garantia': 'Status Garantia',
                'Dias_Restantes': 'Dias Restantes',
                'Data_Garantia_Str': 'Término Garantia'
            }
            if modelo_col:
                rename_map[modelo_col] = 'Modelo'
            if serial_col:
                rename_map[serial_col] = 'Serial/IMEI'
            
            df_gb_display.rename(columns=rename_map, inplace=True)
            
            st.dataframe(
                df_gb_display,
                column_config={
                    "Status Garantia": st.column_config.TextColumn("Status", width="small"),
                    "Dias Restantes": st.column_config.NumberColumn("Dias", format="%d"),
                    "Código BPCS": st.column_config.TextColumn("BPCS", width="small"),
                    "Nome do Dispositivo": st.column_config.TextColumn("Nome Dispositivo", width="medium")
                },
                hide_index=True,
                use_container_width=True
            )
            
            # Botões de Exportação GB
            st.markdown("---")
            st.subheader("📥 Exportar Dados GB Filtrados")
            criar_botoes_exportacao(df_gb_display, "inventario_gb", "Inventario_GB", "gb")


# ==============================================================================
# ABA 3: MONITORES
# ==============================================================================
with tab_monitores:
    st.title(f"{config.ABAS_DASHBOARD['monitores']['icone']} {config.ABAS_DASHBOARD['monitores']['titulo']}")
    st.markdown(f"*{config.ABAS_DASHBOARD['monitores']['descricao']}*")
    st.markdown("---")

    if df_monitores.empty:
        st.info("ℹ️ Nenhum monitor encontrado nos snapshots. Aguarde a próxima atualização dos scripts de coleta.")
    else:
        # Toggle para incluir/excluir telas internas de notebooks (padrão: excluir)
        _garantir_session("incluir_telas_internas_notebook", False)
        
        # Filtros locais para monitores
        if st.session_state.filtro_local_mon is None:
            st.session_state.filtro_local_mon = sorted(df_monitores['Local'].dropna().unique().tolist())
        
        col_f1, col_f2, col_f3 = st.columns([2, 1, 1])
        with col_f1:
            filtro_local_mon = st.multiselect(
                "🏪 Local",
                options=sorted(df_monitores['Local'].dropna().unique().tolist()),
                key="filtro_local_mon"
            )
        with col_f2:
            busca_mon = st.text_input("🔎 Buscar (Modelo, Serial, ID_Unico, Usuário)", key="busca_mon")
        with col_f3:
            incluir_internas = st.checkbox(
                "📱 Incluir telas internas de notebooks",
                value=st.session_state.incluir_telas_internas_notebook,
                key="incluir_telas_internas_notebook",
                help="Quando desmarcado (padrão), telas embutidas de notebooks (modelo genérico + serial inválido) são ocultadas do inventário. Monitores externos em notebooks continuam visíveis."
            )
            if st.button("🔄 Resetar", key="reset_mon", type="secondary"):
                st.session_state.filtro_local_mon = None
                st.session_state.busca_mon = ""
                st.session_state.incluir_telas_internas_notebook = False
                st.rerun()

        # Filtros seguros com verificação de colunas
        df_mon_filtrado = df_monitores.copy()
        
        # Filtro padrão: exclui telas internas de notebooks (a menos que toggle esteja ativo)
        if not incluir_internas and 'is_monitor_interno_notebook' in df_mon_filtrado.columns:
            df_mon_filtrado = df_mon_filtrado[~df_mon_filtrado['is_monitor_interno_notebook']].copy()
        
        if 'Local' in df_mon_filtrado.columns:
            df_mon_filtrado = df_mon_filtrado[df_mon_filtrado['Local'].isin(filtro_local_mon)].copy()
        if busca_mon:
            busca_escaped = re.escape(busca_mon)
            mask = pd.Series(False, index=df_mon_filtrado.index)
            if 'Modelo_Monitor' in df_mon_filtrado.columns:
                mask |= df_mon_filtrado['Modelo_Monitor'].str.contains(busca_escaped, case=False, na=False)
            if 'Serial_Monitor' in df_mon_filtrado.columns:
                mask |= df_mon_filtrado['Serial_Monitor'].str.contains(busca_escaped, case=False, na=False)
            if 'ID_Unico_Monitor' in df_mon_filtrado.columns:
                mask |= df_mon_filtrado['ID_Unico_Monitor'].str.contains(busca_escaped, case=False, na=False)
            if 'Usuario' in df_mon_filtrado.columns:
                mask |= df_mon_filtrado['Usuario'].str.contains(busca_escaped, case=False, na=False)
            df_mon_filtrado = df_mon_filtrado[mask]

        # KPIs Monitores
        col_k1, col_k2, col_k3 = st.columns(3)
        with col_k1:
            st.markdown(render_metric_card("Total Monitores", len(df_mon_filtrado), icone=config.ICONES_KPI.get('monitores_unicos', '📊')), unsafe_allow_html=True)
        with col_k2:
            st.markdown(render_metric_card("Modelos Únicos", df_mon_filtrado['Modelo_Monitor'].nunique() if 'Modelo_Monitor' in df_mon_filtrado.columns else 0, icone=config.ICONES_KPI.get('modelos', '📊')), unsafe_allow_html=True)
        with col_k3:
            st.markdown(render_metric_card("Locais", df_mon_filtrado['Local'].nunique() if 'Local' in df_mon_filtrado.columns else 0, icone=config.ICONES_KPI.get('locais', '📊')), unsafe_allow_html=True)

        st.markdown("---")

        # Tabela - REQ 3: mostra ID_Unico prioritário (seguro para colunas faltando)
        mon_display_cols = []
        for col in ['Local', 'Usuario', 'Modelo_Monitor', 'ID_Unico_Monitor', 'Serial_Monitor', 'Identificador_Unico', 'Data_Snapshot_Str']:
            if col in df_mon_filtrado.columns:
                mon_display_cols.append(col)
        df_mon_display = df_mon_filtrado[mon_display_cols].copy() if mon_display_cols else pd.DataFrame()
        
        rename_map = {
            'Usuario': 'Usuário',
            'Modelo_Monitor': 'Modelo',
            'ID_Unico_Monitor': 'ID Único (Prioritário)',
            'Serial_Monitor': 'Nº Série (Legado)',
            'Identificador_Unico': 'Identificador Usado',
            'Data_Snapshot_Str': 'Último Snapshot'
        }
        df_mon_display.rename(columns={k: v for k, v in rename_map.items() if k in df_mon_display.columns}, inplace=True)

        st.dataframe(
            df_mon_display,
            column_config={
                "ID Único (Prioritário)": st.column_config.TextColumn("ID Único", width="medium"),
                "Nº Série (Legado)": st.column_config.TextColumn("Nº Série", width="medium"),
                "Identificador Usado": st.column_config.TextColumn("Identificador", width="medium"),
            },
            hide_index=True,
            use_container_width=True
        )

        # Exportação
        st.markdown("---")
        criar_botoes_exportacao(df_mon_display, "monitores_inventario", "Monitores", "monitores")


# ==============================================================================
# ABA 3: IMPRESSORAS & POS
# ==============================================================================
with tab_impressoras_pos:
    st.title(f"{config.ABAS_DASHBOARD['impressoras_pos']['icone']} {config.ABAS_DASHBOARD['impressoras_pos']['titulo']}")
    st.markdown(f"*{config.ABAS_DASHBOARD['impressoras_pos']['descricao']}*")
    st.markdown("---")

    # Sub-abas para Impressoras e POS
    sub_tab_imp, sub_tab_pos = st.tabs(["🖨️ Impressoras", "🏪 Dispositivos POS"])

    # --- SUB-ABA: IMPRESSORAS ---
    with sub_tab_imp:
        if df_impressoras.empty:
            st.info("ℹ️ Nenhuma impressora encontrada nos snapshots.")
        else:
            # Filtros
            if st.session_state.filtro_local_imp is None:
                st.session_state.filtro_local_imp = sorted(df_impressoras['Local'].dropna().unique().tolist())
            if st.session_state.filtro_tipo_imp is None:
                st.session_state.filtro_tipo_imp = ['Fisica', 'Virtual']
            
            col_f1, col_f2, col_f3 = st.columns([2, 1, 1])
            with col_f1:
                filtro_local_imp = st.multiselect(
                    "🏪 Local",
                    options=sorted(df_impressoras['Local'].dropna().unique().tolist()),
                    key="filtro_local_imp"
                )
            with col_f2:
                filtro_tipo_imp = st.multiselect(
                    "📋 Tipo",
                    options=['Fisica', 'Virtual'],
                    key="filtro_tipo_imp",
                    format_func=lambda x: "🖨️ Física" if x == 'Fisica' else "📄 Virtual"
                )
            with col_f3:
                busca_imp = st.text_input("🔎 Buscar (Nome, Modelo, Serial, IP)", key="busca_imp")
                if st.button("🔄 Resetar", key="reset_imp", type="secondary"):
                    st.session_state.filtro_local_imp = None
                    st.session_state.filtro_tipo_imp = None
                    st.session_state.busca_imp = ""
                    st.rerun()

            # Filtros seguros com verificação de colunas
            df_imp_filtrado = df_impressoras.copy()
            if 'Local' in df_imp_filtrado.columns:
                df_imp_filtrado = df_imp_filtrado[df_imp_filtrado['Local'].isin(filtro_local_imp)].copy()
            if 'Tipo_Impressora' in df_imp_filtrado.columns:
                df_imp_filtrado = df_imp_filtrado[df_imp_filtrado['Tipo_Impressora'].isin(filtro_tipo_imp)].copy()
            if busca_imp:
                busca_escaped = re.escape(busca_imp)
                mask = pd.Series(False, index=df_imp_filtrado.index)
                if 'Nome_Impressora' in df_imp_filtrado.columns:
                    mask |= df_imp_filtrado['Nome_Impressora'].str.contains(busca_escaped, case=False, na=False)
                if 'Modelo_Impressora' in df_imp_filtrado.columns:
                    mask |= df_imp_filtrado['Modelo_Impressora'].str.contains(busca_escaped, case=False, na=False)
                if 'Serial_Impressora' in df_imp_filtrado.columns:
                    mask |= df_imp_filtrado['Serial_Impressora'].str.contains(busca_escaped, case=False, na=False)
                if 'IP_Impressora' in df_imp_filtrado.columns:
                    mask |= df_imp_filtrado['IP_Impressora'].str.contains(busca_escaped, case=False, na=False)
                df_imp_filtrado = df_imp_filtrado[mask]

            # KPIs Impressoras
            tipo_col = 'Tipo_Impressora' if 'Tipo_Impressora' in df_imp_filtrado.columns else None
            local_col = 'Local' if 'Local' in df_imp_filtrado.columns else None
            
            fisicas = len(df_imp_filtrado[df_imp_filtrado[tipo_col] == 'Fisica']) if tipo_col else 0
            virtuais = len(df_imp_filtrado[df_imp_filtrado[tipo_col] == 'Virtual']) if tipo_col else 0
            
            col_k1, col_k2, col_k3, col_k4 = st.columns(4)
            with col_k1:
                st.markdown(render_metric_card("Total", len(df_imp_filtrado), icone=config.ICONES_KPI.get('impressoras_fisicas', '📊')), unsafe_allow_html=True)
            with col_k2:
                st.markdown(render_metric_card("🖨️ Físicas", fisicas, icone=config.ICONES_KPI.get('impressoras_fisicas', '📊'), valor_classe="ok"), unsafe_allow_html=True)
            with col_k3:
                st.markdown(render_metric_card("📄 Virtuais", virtuais, icone="📄", valor_classe="warning" if virtuais > 0 else "ok"), unsafe_allow_html=True)
            with col_k4:
                st.markdown(render_metric_card("Locais", df_imp_filtrado[local_col].nunique() if local_col else 0, icone=config.ICONES_KPI.get('locais', '📊')), unsafe_allow_html=True)

            st.markdown("---")

            # Tabela (seguro para colunas faltando)
            imp_display_cols = []
            for col in ['Local', 'Nome_Impressora', 'Modelo_Impressora', 'Serial_Impressora', 'IP_Impressora', 'Tipo_Impressora', 'Data_Snapshot_Str']:
                if col in df_imp_filtrado.columns:
                    imp_display_cols.append(col)
            df_imp_display = df_imp_filtrado[imp_display_cols].copy() if imp_display_cols else pd.DataFrame()
            
            if 'Tipo_Impressora' in df_imp_display.columns:
                df_imp_display['Tipo_Impressora'] = df_imp_display['Tipo_Impressora'].map({'Fisica': '🖨️ Física', 'Virtual': '📄 Virtual'})
            
            rename_map = {
                'Nome_Impressora': 'Nome',
                'Modelo_Impressora': 'Modelo',
                'Serial_Impressora': 'Serial',
                'IP_Impressora': 'IP',
                'Tipo_Impressora': 'Tipo',
                'Data_Snapshot_Str': 'Último Snapshot'
            }
            df_imp_display.rename(columns={k: v for k, v in rename_map.items() if k in df_imp_display.columns}, inplace=True)

            st.dataframe(
                df_imp_display,
                column_config={
                    "Tipo": st.column_config.TextColumn("Tipo", width="small"),
                    "Serial": st.column_config.TextColumn("Serial", width="medium"),
                    "IP": st.column_config.TextColumn("IP", width="medium"),
                },
                hide_index=True,
                use_container_width=True
            )

            # Exportação
            st.markdown("---")
            criar_botoes_exportacao(df_imp_display, "impressoras_inventario", "Impressoras", "impressoras")

    # --- SUB-ABA: DISPOSITIVOS POS ---
    with sub_tab_pos:
        if df_pos.empty:
            st.info("ℹ️ Nenhum dispositivo POS detectado nos snapshots.")
            st.caption("💡 Dispositivos POS são extraídos da subseção 'Dispositivos POS brutos' dentro da seção IMPRESSORAS DETECTADA dos snapshots v6.5.0+")
        else:
            # Filtros
            if st.session_state.filtro_local_pos is None:
                st.session_state.filtro_local_pos = sorted(df_pos['Local'].dropna().unique().tolist())
            
            col_f1, col_f2 = st.columns([2, 1])
            with col_f1:
                filtro_local_pos = st.multiselect(
                    "🏪 Local",
                    options=sorted(df_pos['Local'].dropna().unique().tolist()),
                    key="filtro_local_pos"
                )
            with col_f2:
                busca_pos = st.text_input("🔎 Buscar (Descrição do dispositivo)", key="busca_pos")
                if st.button("🔄 Resetar", key="reset_pos", type="secondary"):
                    st.session_state.filtro_local_pos = None
                    st.session_state.busca_pos = ""
                    st.rerun()

            # Verifica se df_pos não está vazio e tem as colunas necessárias
            if not df_pos.empty and 'Local' in df_pos.columns:
                df_pos_filtrado = df_pos[df_pos['Local'].isin(filtro_local_pos)].copy()
                if busca_pos and 'Dispositivo_POS' in df_pos_filtrado.columns:
                    busca_escaped = re.escape(busca_pos)
                    df_pos_filtrado = df_pos_filtrado[df_pos_filtrado['Dispositivo_POS'].str.contains(busca_escaped, case=False, na=False)]
            else:
                df_pos_filtrado = pd.DataFrame()

            # KPIs POS
            col_k1, col_k2 = st.columns(2)
            with col_k1:
                st.markdown(render_metric_card("Dispositivos POS", len(df_pos_filtrado), icone="🏪"), unsafe_allow_html=True)
            with col_k2:
                st.markdown(render_metric_card("Locais", df_pos_filtrado['Local'].nunique() if not df_pos_filtrado.empty and 'Local' in df_pos_filtrado.columns else 0, icone=config.ICONES_KPI.get('locais', '📊')), unsafe_allow_html=True)

            st.markdown("---")

            # Tabela (seguro para colunas faltando)
            pos_display_cols = []
            for col in ['Local', 'Dispositivo_POS', 'Data_Snapshot_Str']:
                if col in df_pos_filtrado.columns:
                    pos_display_cols.append(col)
            df_pos_display = df_pos_filtrado[pos_display_cols].copy() if pos_display_cols else pd.DataFrame()
            
            rename_map = {
                'Dispositivo_POS': 'Dispositivo Detectado',
                'Data_Snapshot_Str': 'Último Snapshot'
            }
            df_pos_display.rename(columns={k: v for k, v in rename_map.items() if k in df_pos_display.columns}, inplace=True)

            st.dataframe(
                df_pos_display,
                column_config={
                    "Dispositivo Detectado": st.column_config.TextColumn("Dispositivo", width="large"),
                },
                hide_index=True,
                use_container_width=True
            )

            # Exportação
            st.markdown("---")
            criar_botoes_exportacao(df_pos_display, "pos_dispositivos", "POS", "pos")


# ==============================================================================
# ABA 4: DIVERGÊNCIAS & SAÚDE
# ==============================================================================
with tab_div_saude:
    st.title(f"{config.ABAS_DASHBOARD['divergencias_saude']['icone']} {config.ABAS_DASHBOARD['divergencias_saude']['titulo']}")
    st.markdown(f"*{config.ABAS_DASHBOARD['divergencias_saude']['descricao']}*")
    st.markdown("---")

    if df_inventario.empty:
        st.info("ℹ️ Nenhum dado de inventário carregado.")
    else:
        # Filtros locais
        if st.session_state.filtro_local_div is None:
            st.session_state.filtro_local_div = sorted(df_inventario['Local'].dropna().unique().tolist())
        if st.session_state.filtro_saude_div is None:
            st.session_state.filtro_saude_div = ['Ativo', 'Atencao', 'Offline']
        if st.session_state.filtro_divergencia_div is None:
            st.session_state.filtro_divergencia_div = [False, True]

        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            filtro_local_div = st.multiselect(
                "🏪 Local",
                options=sorted(df_inventario['Local'].dropna().unique().tolist()),
                key="filtro_local_div"
            )
        with col_f2:
            filtro_saude_div = st.multiselect(
                "🚦 Saúde",
                options=['Ativo', 'Atencao', 'Offline'],
                key="filtro_saude_div",
                format_func=lambda x: {'Ativo': '🟢 Ativo', 'Atencao': '🟡 Atenção', 'Offline': '🔴 Offline'}[x]
            )
        with col_f3:
            filtro_divergencia_div = st.multiselect(
                "⚠️ Divergência",
                options=[False, True],
                key="filtro_divergencia_div",
                format_func=lambda x: "⚠️ Com divergência" if x else "✅ Sem divergência"
            )
            if st.button("🔄 Resetar", key="reset_div", type="secondary"):
                st.session_state.filtro_local_div = None
                st.session_state.filtro_saude_div = None
                st.session_state.filtro_divergencia_div = None
                st.rerun()

        # Filtros seguros com verificação de colunas
        df_div = df_inventario.copy()
        mask = pd.Series(True, index=df_div.index)
        if 'Local' in df_div.columns:
            mask &= df_div['Local'].isin(filtro_local_div)
        if 'saude_parque' in df_div.columns:
            mask &= df_div['saude_parque'].isin(filtro_saude_div)
        if 'divergencia_local' in df_div.columns:
            mask &= df_div['divergencia_local'].isin(filtro_divergencia_div)
        df_div = df_div[mask].copy()

        # --- SEÇÃO 1: DIVERGÊNCIAS LOCAL × HOSTNAME ---
        st.subheader("⚠️ Divergências Local × Hostname")
        if 'divergencia_local' in df_div.columns:
            df_divergencias = df_div[df_div['divergencia_local'] == True].copy()
        else:
            df_divergencias = pd.DataFrame()
        
        if df_divergencias.empty:
            st.success("✅ Nenhuma divergência detectada com os filtros atuais.")
        else:
            st.warning(f"🚨 **{len(df_divergencias)} estação(ões) com divergência** — O código numérico do Local não confere com o prefixo do Hostname. Indica máquina remanejada sem renomear.")
            
            # Extrai códigos para exibição (seguro)
            if 'Local' in df_divergencias.columns:
                df_divergencias['Cod_Local'] = df_divergencias['Local'].apply(parser.extrair_codigo_local)
            if 'Nome_Computador' in df_divergencias.columns:
                df_divergencias['Pref_Hostname'] = df_divergencias['Nome_Computador'].apply(parser.extrair_prefixo_hostname)
            
            # Seleciona apenas colunas que existem
            display_cols = []
            for col in ['Local', 'Cod_Local', 'Nome_Computador', 'Pref_Hostname', 'Usuario', 'saude_parque', 'Data_Snapshot_Str']:
                if col in df_divergencias.columns:
                    display_cols.append(col)
            df_div_display = df_divergencias[display_cols].copy() if display_cols else pd.DataFrame()
            
            if 'saude_parque' in df_div_display.columns:
                df_div_display['saude_parque'] = df_div_display['saude_parque'].map({
                    'Ativo': '🟢 Ativo', 'Atencao': '🟡 Atenção', 'Offline': '🔴 Offline'
                })
            
            rename_map = {
                'Cod_Local': 'Código Local',
                'Nome_Computador': 'Hostname',
                'Pref_Hostname': 'Prefixo Hostname',
                'Usuario': 'Usuário',
                'saude_parque': 'Saúde',
                'Data_Snapshot_Str': 'Último Snapshot'
            }
            df_div_display.rename(columns={k: v for k, v in rename_map.items() if k in df_div_display.columns}, inplace=True)

            st.dataframe(
                df_div_display,
                column_config={
                    "Código Local": st.column_config.TextColumn("Cod. Local", width="small"),
                    "Prefixo Hostname": st.column_config.TextColumn("Pref. Host", width="small"),
                },
                hide_index=True,
                use_container_width=True
            )

        st.markdown("---")

        # --- SEÇÃO 2: SEMÁFORO DE SAÚDE DO PARQUE ---
        st.subheader("🚦 Semáforo de Saúde do Parque")
        
        # Contadores por saúde - seguro para df vazio
        if not df_div.empty and 'saude_parque' in df_div.columns:
            saude_counts = df_div['saude_parque'].value_counts().reindex(['Ativo', 'Atencao', 'Offline'], fill_value=0)
        else:
            saude_counts = pd.Series({'Ativo': 0, 'Atencao': 0, 'Offline': 0})
        
        col_s1, col_s2, col_s3 = st.columns(3)
        with col_s1:
            st.markdown(render_metric_card("🟢 Ativas (≤48h)", int(saude_counts.get('Ativo', 0)), icone=config.ICONES_KPI.get('ativas_48h', '📊'), valor_classe="ok"), unsafe_allow_html=True)
        with col_s2:
            st.markdown(render_metric_card("🟡 Atenção (48h-7d)", int(saude_counts.get('Atencao', 0)), icone=config.ICONES_KPI.get('atencao_offline', '📊'), valor_classe="warning"), unsafe_allow_html=True)
        with col_s3:
            st.markdown(render_metric_card("🔴 Offline (>7d)", int(saude_counts.get('Offline', 0)), icone=config.ICONES_KPI.get('atencao_offline', '📊'), valor_classe="critical"), unsafe_allow_html=True)

        # Gráfico de saúde por local
        if not df_div.empty:
            saude_local = df_div.groupby(['Local', 'saude_parque']).size().unstack(fill_value=0)
            # Garante ordem das colunas
            for col in ['Ativo', 'Atencao', 'Offline']:
                if col not in saude_local.columns:
                    saude_local[col] = 0
            saude_local = saude_local[['Ativo', 'Atencao', 'Offline']].reset_index()
            
            fig_saude_local = px.bar(
                saude_local, x='Local', y=['Ativo', 'Atencao', 'Offline'],
                title='Saúde das Estações por Unidade',
                color_discrete_map={
                    'Ativo': config.CORES['verde_ativo'],
                    'Atencao': config.CORES['amarelo_atencao'],
                    'Offline': config.CORES['vermelho_critico']
                },
                barmode='stack'
            )
            fig_saude_local = apply_dashboard_theme(fig_saude_local)
            fig_saude_local.update_layout(xaxis_tickangle=-45, legend_title_text='Status')
            st.plotly_chart(fig_saude_local, use_container_width=True)

        st.markdown("---")

        # --- SEÇÃO 3: MÁQUINAS OFFLINE / CRÍTICAS (DETALHE) ---
        st.subheader("🔴 Estações Offline / Críticas (Sem snapshot > 7 dias)")
        if 'saude_parque' in df_div.columns:
            df_offline = df_div[df_div['saude_parque'] == 'Offline'].copy()
        else:
            df_offline = pd.DataFrame()
        
        if df_offline.empty:
            st.success("✅ Nenhuma estação offline com os filtros atuais.")
        else:
            if 'Data_Snapshot' in df_offline.columns:
                df_offline['Dias_Sem_Snapshot'] = df_offline['Data_Snapshot'].apply(calcular_dias_sem_snapshot)
                df_offline = df_offline.sort_values('Dias_Sem_Snapshot', ascending=False)
            
            # Seleciona apenas colunas que existem
            display_cols = []
            for col in ['Local', 'Nome_Computador', 'Usuario', 'Dias_Sem_Snapshot', 'Data_Snapshot_Str', 'RustDesk', 'AnyDesk']:
                if col in df_offline.columns:
                    display_cols.append(col)
            df_off_display = df_offline[display_cols].copy() if display_cols else pd.DataFrame()
            
            rename_map = {
                'Nome_Computador': 'Hostname',
                'Usuario': 'Usuário',
                'Dias_Sem_Snapshot': 'Dias s/ Snapshot',
                'Data_Snapshot_Str': 'Último Snapshot'
            }
            df_off_display.rename(columns={k: v for k, v in rename_map.items() if k in df_off_display.columns}, inplace=True)

            st.dataframe(
                df_off_display,
                column_config={
                    "Dias s/ Snapshot": st.column_config.NumberColumn("Dias", format="%d", width="small"),
                    "RustDesk": st.column_config.TextColumn("RustDesk", width="medium"),
                    "AnyDesk": st.column_config.TextColumn("AnyDesk", width="medium"),
                },
                hide_index=True,
                use_container_width=True
            )

        # Exportação combinada
        st.markdown("---")
        st.subheader("📥 Exportar Relatórios de Divergências & Saúde")
        col_exp1, col_exp2 = st.columns(2)
        with col_exp1:
            if not df_divergencias.empty:
                criar_botoes_exportacao(df_div_display, "divergencias_local_hostname", "Divergencias", "divergencias")
        with col_exp2:
            if not df_offline.empty:
                criar_botoes_exportacao(df_off_display, "estacoes_offline", "Offline", "offline")


# ==============================================================================
# ABA 6: CELULARES ADMINISTRATIVOS
# ==============================================================================
with tab_celulares:
    st.title(f"{config.ABAS_DASHBOARD['celulares_admin']['icone']} {config.ABAS_DASHBOARD['celulares_admin']['titulo']}")
    st.markdown(f"*{config.ABAS_DASHBOARD['celulares_admin']['descricao']}*")
    st.markdown("---")

    if df_celulares.empty:
        st.warning("⚠️ Nenhum dado encontrado na planilha Celulares Administrativos. Verifique o compartilhamento da planilha.")
    else:
        # Filtros dedicados de Celulares
        if st.session_state.filtro_local_cel is None:
            st.session_state.filtro_local_cel = sorted(df_celulares['Local'].dropna().unique().tolist())
        if st.session_state.filtro_politica_cel is None:
            st.session_state.filtro_politica_cel = sorted(df_celulares['Politica'].dropna().unique().tolist())
        if st.session_state.filtro_modelo_cel is None:
            st.session_state.filtro_modelo_cel = sorted(df_celulares['Modelo'].dropna().unique().tolist())
        if st.session_state.filtro_status_cel is None:
            st.session_state.filtro_status_cel = sorted(df_celulares['Status_Comunicacao'].dropna().unique().tolist())

        col_f1, col_f2 = st.columns([2, 1])
        with col_f1:
            filtro_local_cel = st.multiselect(
                "🏪 Local",
                options=sorted(df_celulares['Local'].dropna().unique().tolist()),
                key="filtro_local_cel"
            )
            filtro_politica_cel = st.multiselect(
                "📋 Política",
                options=sorted(df_celulares['Politica'].dropna().unique().tolist()),
                key="filtro_politica_cel"
            )
            filtro_modelo_cel = st.multiselect(
                "📱 Modelo",
                options=sorted(df_celulares['Modelo'].dropna().unique().tolist()),
                key="filtro_modelo_cel"
            )
            filtro_status_cel = st.multiselect(
                "📡 Status de Comunicação",
                options=sorted(df_celulares['Status_Comunicacao'].dropna().unique().tolist()),
                key="filtro_status_cel"
            )
        with col_f2:
            busca_cel = st.text_input("🔎 Buscar (Nome, Responsável, IMEI, Serial)", key="busca_cel")
            if st.button("🔄 Resetar Filtros (Celulares)", key="reset_cel", type="secondary"):
                st.session_state.filtro_local_cel = None
                st.session_state.filtro_politica_cel = None
                st.session_state.filtro_modelo_cel = None
                st.session_state.filtro_status_cel = None
                st.session_state.busca_cel = ""
                st.rerun()

        # Aplicação dos Filtros
        df_cel_filtrado = df_celulares.copy()
        if 'Local' in df_cel_filtrado.columns:
            df_cel_filtrado = df_cel_filtrado[df_cel_filtrado['Local'].isin(filtro_local_cel)].copy()
        if 'Politica' in df_cel_filtrado.columns:
            df_cel_filtrado = df_cel_filtrado[df_cel_filtrado['Politica'].isin(filtro_politica_cel)].copy()
        if 'Modelo' in df_cel_filtrado.columns:
            df_cel_filtrado = df_cel_filtrado[df_cel_filtrado['Modelo'].isin(filtro_modelo_cel)].copy()
        if 'Status_Comunicacao' in df_cel_filtrado.columns:
            df_cel_filtrado = df_cel_filtrado[df_cel_filtrado['Status_Comunicacao'].isin(filtro_status_cel)].copy()
        
        if busca_cel:
            busca_escaped = re.escape(busca_cel)
            mask_cel = (
                df_cel_filtrado['Nome_Dispositivo'].str.contains(busca_escaped, case=False, na=False) |
                df_cel_filtrado['Responsavel'].str.contains(busca_escaped, case=False, na=False) |
                df_cel_filtrado['IMEI'].str.contains(busca_escaped, case=False, na=False) |
                df_cel_filtrado['Serial'].str.contains(busca_escaped, case=False, na=False)
            )
            df_cel_filtrado = df_cel_filtrado[mask_cel]

        # CORREÇÃO: mensagem quando filtros não retornam resultados
        if df_cel_filtrado.empty:
            st.info("ℹ️ Nenhum celular encontrado com os filtros aplicados. Tente ajustar os filtros.")
        else:
            # KPIs de Celulares
            st.subheader("📊 Visão Geral dos Celulares")
            col1, col2, col3, col4, col5 = st.columns(5)
            
            total_cel = len(df_cel_filtrado)
            cel_ok = len(df_cel_filtrado[df_cel_filtrado['Status_Comunicacao'] == '🟢 OK'])
            cel_desat = len(df_cel_filtrado[df_cel_filtrado['Status_Comunicacao'] == '🔴 Desatualizado'])
            
            # MELHORIA: Metric cards com badges
            with col1:
                st.markdown(render_metric_card("Total de Celulares", total_cel, icone=config.ICONES_KPI.get('computadores', '📊')), unsafe_allow_html=True)
            with col2:
                st.markdown(render_metric_card("🟢 Atualizados", cel_ok, icone=config.ICONES_KPI.get('computadores', '📊'), valor_classe="ok"), unsafe_allow_html=True)
            with col3:
                st.markdown(render_metric_card("🔴 Desatualizados", cel_desat, icone=config.ICONES_KPI.get('computadores', '📊'), badge_valor=cel_desat, badge_label="🔴", valor_classe="critical"), unsafe_allow_html=True)
            with col4:
                st.markdown(render_metric_card("Locais com Celulares", df_cel_filtrado['Local'].nunique(), icone=config.ICONES_KPI.get('locais', '📊')), unsafe_allow_html=True)
            with col5:
                st.markdown(render_metric_card("Modelos Diferentes", df_cel_filtrado['Modelo'].nunique(), icone=config.ICONES_KPI.get('modelos', '📊')), unsafe_allow_html=True)
            
            st.markdown("---")
            
            # Gráficos de Celulares
            st.subheader("📈 Distribuição")
            col_g1, col_g2, col_g3 = st.columns(3)
            
            with col_g1:
                if not df_cel_filtrado.empty:
                    fig_cel_local = px.bar(
                        df_cel_filtrado, 
                        x='Local', 
                        title='Celulares por Local', 
                        color_discrete_sequence=[config.CORES['primaria']]
                    )
                    fig_cel_local = apply_dashboard_theme(fig_cel_local)
                    st.plotly_chart(fig_cel_local, use_container_width=True)
            
            with col_g2:
                if not df_cel_filtrado.empty:
                    fig_cel_pol = px.pie(
                        df_cel_filtrado, 
                        names='Politica', 
                        title='Distribuição por Política', 
                        hole=0.4, 
                        color_discrete_sequence=[config.CORES['primaria'], config.CORES['amarelo_atencao'], config.CORES['verde_ativo']]
                    )
                    fig_cel_pol = apply_dashboard_theme(fig_cel_pol)
                    fig_cel_pol.update_traces(textposition='inside', textinfo='percent+label')
                    st.plotly_chart(fig_cel_pol, use_container_width=True)
            
            with col_g3:
                if not df_cel_filtrado.empty:
                    top_modelos_cel = df_cel_filtrado['Modelo'].value_counts().head(10).reset_index()
                    top_modelos_cel.columns = ['Modelo', 'Quantidade']
                    fig_cel_modelo = px.bar(
                        top_modelos_cel, 
                        x='Quantidade', 
                        y='Modelo', 
                        orientation='h', 
                        title='Top 10 Modelos de Celulares', 
                        color_discrete_sequence=[config.CORES['verde_ativo']]
                    )
                    fig_cel_modelo = apply_dashboard_theme(fig_cel_modelo)
                    st.plotly_chart(fig_cel_modelo, use_container_width=True)
            
            st.markdown("---")
            
            # Tabela de Celulares
            st.subheader("📱 Inventário de Celulares")
            
            # Colunas seguras (filtrando apenas as que existem em df_cel_filtrado)
            colunas_cel_exibir = [
                'Status_Comunicacao', 'Local', 'Responsavel', 'Nome_Dispositivo', 
                'Modelo', 'IMEI', 'Serial', 'Politica', 'Versao_SO', 
                'Dias_Sem_Comunicacao', 'Data_Ultimo_Envio_Str', 'IP_Local'
            ]
            colunas_cel_exibir = [c for c in colunas_cel_exibir if c in df_cel_filtrado.columns]
            df_cel_display = df_cel_filtrado[colunas_cel_exibir].copy()
            
            rename_map = {
                'Status_Comunicacao': 'Status',
                'Responsavel': 'Responsável',
                'Nome_Dispositivo': 'Nome do Dispositivo',
                'Serial': 'Nº de Série',
                'Politica': 'Política',
                'Versao_SO': 'Versão SO',
                'Dias_Sem_Comunicacao': 'Dias sem Comunicação',
                'Data_Ultimo_Envio_Str': 'Último Envio',
                'IP_Local': 'IP Local'
            }
            df_cel_display.rename(columns=rename_map, inplace=True)
            
            st.dataframe(
                df_cel_display,
                column_config={
                    "Status": st.column_config.TextColumn("Status", width="small"),
                    "Nº de Série": st.column_config.TextColumn("Nº de Série", width="medium"),
                    "IMEI": st.column_config.TextColumn("IMEI", width="medium"),
                    "Responsável": st.column_config.TextColumn("Responsável", width="small"),
                    "IP Local": st.column_config.TextColumn("IP Local", width="medium"),
                    "Dias sem Comunicação": st.column_config.NumberColumn("Dias", format="%d")
                },
                hide_index=True,
                use_container_width=True
            )
            
            # Exportação de Celulares
            st.markdown("---")
            st.subheader("📥 Exportar Celulares")
            criar_botoes_exportacao(df_cel_display, "celulares", "Celulares", "cel")