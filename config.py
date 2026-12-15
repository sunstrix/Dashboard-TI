import os
from dotenv import load_dotenv

# Carrega variáveis de ambiente do arquivo .env (se existir)
load_dotenv()

# ==============================================================================
# CONFIGURAÇÕES DO GOOGLE DRIVE
# ==============================================================================
# CORREÇÃO FASE 2 (SEGURANÇA/CONFIG): IDs de infraestrutura agora são lidos de
# variáveis de ambiente (.env local ou Settings > Secrets no Streamlit Cloud).
# O valor atual permanece como fallback padrão para NÃO quebrar instalações
# existentes que ainda não configuraram as variáveis.

# ID da pasta pública onde os snapshots .txt são salvos
DRIVE_FOLDER_ID = os.getenv("DRIVE_FOLDER_ID", "1EldWrM7U2tP4SPoGczMJyNdIIIcCsX3d")

# A API Key é lida de variável de ambiente por segurança.
# Nunca hardcode a chave diretamente aqui.
GOOGLE_API_KEY = os.getenv("GOOGLE_DRIVE_API_KEY", "")

# ==============================================================================
# CONFIGURAÇÕES DO GOOGLE SHEETS (INVENTÁRIO GB)
# ==============================================================================
# ID da planilha pública do Google Sheets (Inventário GB - PDV)
SHEETS_SPREADSHEET_ID = os.getenv("SHEETS_SPREADSHEET_ID", "1Vr4T1x8nKDxh5O4AcSXqlHrfqZh8WIcAD-HOm9KRHiA")

# Aba da planilha que contém os dados de equipamentos GB
SHEETS_ABA_PDV = "PDV"

# GID (ID numérico) da aba PDV na planilha
# Para encontrar: abra a planilha, clique na aba PDV, e copie o número após #gid= na URL
# Exemplo: https://docs.google.com/spreadsheets/d/.../edit#gid=123456789
SHEETS_GID_PDV = os.getenv("SHEETS_GID_PDV", "1312090202")  # GID correto da aba PDV

# ==============================================================================
# CONFIGURAÇÕES DO GOOGLE SHEETS (CELULARES ADMINISTRATIVOS)
# ==============================================================================
# ID da planilha pública do Google Sheets (Relatório de Celulares)
SHEETS_SPREADSHEET_ID_CELULARES = os.getenv("SHEETS_SPREADSHEET_ID_CELULARES", "1JBJDDeev78OxcGbcviKnPKERMMazZVct-khEXPMZUuU")

# Aba da planilha que contém os dados de celulares
SHEETS_ABA_CELULARES = "Relatório_Dispositivos"

# GID (ID numérico) da aba de celulares
# Para encontrar: abra a planilha, clique na aba, e copie o número após #gid= na URL
SHEETS_GID_CELULARES = os.getenv("SHEETS_GID_CELULARES", "0")  # GID da aba Relatório_Dispositivos (ajustar se necessário)

# ==============================================================================
# CONFIGURAÇÕES DE CACHE E PERFORMANCE
# ==============================================================================
# Tempo de vida do cache do Streamlit (em segundos).
# 3600 segundos = 1 hora. Evita estouro de cota da API do Google.
CACHE_TTL = 3600

# MELHORIA 7: Cache curto para dados que precisam de atualização mais frequente
# 600 segundos = 10 minutos. Usado para dados dinâmicos ou processamentos pesados.
CACHE_TTL_CURTO = 600

# ==============================================================================
# CONFIGURAÇÕES DE FUSO HORÁRIO
# ==============================================================================
import pytz
TZ_BR = pytz.timezone("America/Sao_Paulo")
TZ_BR_STR = "America/Sao_Paulo"

# ==============================================================================
# REGRAS DE NEGÓCIO
# ==============================================================================
# Número de dias sem atualização para considerar uma máquina "Desatualizada"
DIAS_LIMITE_ATRASO = 30

# Número de dias para considerar garantia "Próxima do Vencimento"
DIAS_LIMITE_GARANTIA_PROXIMA = 90

# --- SEMÁFORO DE SAÚDE DO PARQUE (REQ 4) ---
# Limites em horas para classificação de saúde da máquina
SAUDE_LIMITE_ATIVO_HORAS = 48       # <= 48h = Ativo (Verde)
SAUDE_LIMITE_ATENCAO_HORAS = 168    # > 48h e <= 168h (7 dias) = Atenção (Amarelo)
# > 168h ou data inválida = Offline/Crítico (Vermelho)

# Nome da empresa e do sistema para exibição no cabeçalho
NOME_EMPRESA = "CP Fani"
NOME_SISTEMA = "Inventário de TI & Suporte Remoto"

# ==============================================================================
# ESTRUTURA DE NAVEGAÇÃO (ABAS) — REQ 5 REBRANDING
# ==============================================================================
ABAS_DASHBOARD = {
    "visao_geral_estacoes": {
        "icone": "🖥️",
        "titulo": "Visão Geral & Estações",
        "descricao": "KPIs consolidados, tabela de estações e ficha técnica detalhada"
    },
    "computadores_boticario": {
        "icone": "💻",
        "titulo": "Inventário GB (Computadores Boticário)",
        "descricao": "Inventário de equipamentos GB com controle de garantia, tipos e modelos"
    },
    "monitores": {
        "icone": "🖥️",
        "titulo": "Monitores",
        "descricao": "Inventário de monitores com ID_Único para contagem exata"
    },
    "impressoras_pos": {
        "icone": "🖨️",
        "titulo": "Impressoras & POS",
        "descricao": "Impressoras físicas vs virtuais e dispositivos POS/PDV"
    },
    "divergencias_saude": {
        "icone": "🚨",
        "titulo": "Divergências & Saúde",
        "descricao": "Alerta Local × Hostname, Semáforo de Saúde e máquinas offline"
    },
    "celulares_admin": {
        "icone": "📱",
        "titulo": "Celulares Administrativos",
        "descricao": "Inventário de celulares corporativos com status de comunicação e políticas"
    }
}

# ==============================================================================
# THRESHOLDS E ÍCONES PARA KPIs
# ==============================================================================
THRESHOLDS_BADGES = {
    "verde": 5,
    "amarelo": 10,
}

ICONES_KPI = {
    "total_estacoes": "🖥️",
    "ativas_48h": "🟢",
    "atencao_offline": "🟡",
    "monitores_unicos": "🖥️",
    "impressoras_fisicas": "🖨️",
    "divergencias_unidade": "🚨",
    "rustdesk": "🔗",
    "anydesk": "🔗",
    "teamviewer": "💻",
    "modelos": "📦",
    "locais": "📍",
    "computadores": "💻",
    "ram_baixa": "⚠️",
    "processadores": "🔧",
    "snapshot_antigo": "📅",
    "default": "📊"
}

# ==============================================================================
# CORES DO TEMA ENTERPRISE DARK — REQ 5 REBRANDING
# ==============================================================================
# Paleta corporativa moderna, sóbria e rápida (alinhada ao Setup_CPFANI)
CORES = {
    # Fundos
    "fundo_app": "#0F1115",        # Grafite profundo - fundo principal
    "fundo_card": "#161920",       # Containers/Cards/Sidebar
    "fundo_input": "#1C2029",      # Inputs e superfícies internas
    "fundo_sidebar": "#161920",    # Sidebar
    
    # Bordas
    "borda": "#252A34",            # Bordas finas 1px
    
    # Textos
    "texto_principal": "#E8EAED",  # Branco suave para leitura
    "texto_secundario": "#8E96A3", # Cinza para labels
    "texto_mudo": "#5E6673",       # Texto desabilitado/placeholder
    
    # Cores de destaque (Primária)
    "primaria": "#2563EB",         # Azul corporativo
    "primaria_hover": "#1D4ED8",
    "primaria_fundo": "rgba(37, 99, 235, 0.12)",
    
    # Semáforos discretos
    "verde_ativo": "#10B981",      # Ativo/OK
    "verde_fundo": "rgba(16, 185, 129, 0.12)",
    "amarelo_atencao": "#F59E0B",  # Atenção/Divergência
    "amarelo_fundo": "rgba(245, 158, 11, 0.12)",
    "vermelho_critico": "#EF4444", # Offline/Crítico
    "vermelho_fundo": "rgba(239, 68, 68, 0.12)",
    
    # Legado (compatibilidade)
    "azul_petroleo": "#0A4D68",
    "ciano_destaque": "#05BFDB",
    "verde_sucesso": "#2ea043",
    "vermelho_erro": "#da3633",
    "amarelo_alerta": "#d29922",
}

# Cores específicas para badges (compatibilidade + novas)
CORES_BADGES = {
    "verde": {
        "fundo": CORES["verde_fundo"],
        "borda": CORES["verde_ativo"],
        "texto": CORES["verde_ativo"]
    },
    "amarelo": {
        "fundo": CORES["amarelo_fundo"],
        "borda": CORES["amarelo_atencao"],
        "texto": CORES["amarelo_atencao"]
    },
    "vermelho": {
        "fundo": CORES["vermelho_fundo"],
        "borda": CORES["vermelho_critico"],
        "texto": CORES["vermelho_critico"]
    },
    "azul": {
        "fundo": CORES["primaria_fundo"],
        "borda": CORES["primaria"],
        "texto": CORES["primaria"]
    },
    "cinza": {
        "fundo": "rgba(94, 102, 115, 0.15)",
        "borda": "#5E6673",
        "texto": "#5E6673"
    }
}

# Configuração base para gráficos Plotly (aplicada globalmente)
PLOTLY_TEMPLATE_CONFIG = {
    "layout": {
        "paper_bgcolor": CORES["fundo_app"],
        "plot_bgcolor": CORES["fundo_app"],
        "font": {"color": CORES["texto_principal"], "family": "Segoe UI, Roboto, Inter, sans-serif"},
        "title_font": {"color": CORES["primaria"], "size": 18},
        "legend_font": {"color": CORES["texto_secundario"]},
        "xaxis": {"gridcolor": CORES["borda"], "zerolinecolor": CORES["borda"]},
        "yaxis": {"gridcolor": CORES["borda"], "zerolinecolor": CORES["borda"]},
        "margin": {"l": 40, "r": 20, "t": 40, "b": 40}
    }
}

# ==============================================================================
# CONSTANTES DE PARSING
# ==============================================================================
SECOES_VALIDAS = ["[ID]", "[HARDWARE]", "[SUPORTE]"]

# ==============================================================================
# MAPEAMENTO BPCS → LOCAL (INVENTÁRIO GB E CELULARES) — REQ 2: 20 LOJAS CP FANI
# ==============================================================================
# Lista oficial das 20 lojas/unidades da CP Fani
# Inclui a nova loja "25341 – Dom Pedro"
MAPEAMENTO_BPCS_LOCAL = {
    "4830": "4830 – MATRIZ",
    "4842": "4842 – METRÓPOLE",
    "5152": "5152 – CORAÇÃO",
    "6105": "6105 – ASSAI",
    "6106": "6106 – DIREITA",
    "6110": "6110 – AROUCE",
    "8001": "8001 – DOM JOSÉ",
    "11576": "11576 – D'AVÓ",
    "12055": "12055 – SÃO BENTO",
    "12056": "12056 – MARECHAL",
    "12605": "12605 – COOP",
    "12645": "12645 – LIGHT",
    "14120": "14120 – ARPEL SBC",
    "14353": "14353 – ARPEL SP",
    "20371": "20371 – METRÔ LUZ",
    "21502": "21502 – BB_SBC",
    "23000": "23000 – OUTLET",
    "23379": "23379 – PIRAPORINHA",
    "25341": "25341 – DOM PEDRO",  # NOVA LOJA - REQ 2
    "14120": "14120 – ARPEL SBC",  # Duplicata intencional para compatibilidade
}

# Lista ordenada de locais para filtros (chaves do mapeamento)
LOCAIS_ORDENADOS = sorted(MAPEAMENTO_BPCS_LOCAL.keys(), key=lambda x: int(x) if x.isdigit() else 999999)

# ==============================================================================
# LISTA DE EXCLUSÕES DO GOOGLE DRIVE
# ==============================================================================
EXCLUSOES_DRIVE = {
    "pastas": ["Boticário"],
    "arquivos": ["google planilhas 20260618_Visao_detalhada_e335a48d9368"]
}

# ==============================================================================
# DETECÇÃO DE NOTEBOOKS E TELAS INTERNAS — REQ 5: FILTRO AUTOMÁTICO
# ==============================================================================
# Palavras-chave (case-insensitive) para identificar modelos de notebook/laptop
# Cobertura: principais famílias corporativas e comerciais (Dell, Lenovo, HP, Samsung, Acer, ASUS, Vaio, Dynabook, Apple, etc.)
NOTEBOOK_MODEL_KEYWORDS = [
    "inspiron", "latitude", "vostro", "xps", "precision",
    "thinkpad", "ideapad", "thinkbook", "yoga", "legion",
    "elitebook", "probook", "pavilion", "envy", "zbook", "compaq",
    "galaxy book", "book",
    "np550", "np350",
    "aspire", "nitro", "travelmate", "swift",
    "vivobook", "zenbook", "tuf", "rog",
    "vaio", "satellite", "dynabook",
    "macbook",
    "notebook", "laptop"
]

# Modelos genéricos de tela embutida (normalizados para lowercase)
# Estes modelos indicam tela interna de notebook quando combinados com serial inválido/ausente
INTERNAL_DISPLAY_MODELS = {
    "", "desconhecido", "unknown", "generic pnp monitor",
    "monitor generico pnp", "monitor genérico pnp",
    "default monitor", "monitor padrao", "monitor padrão",
    "internal", "built-in", "lcd"
}

# Serials inválidos/ausentes que indicam tela interna de notebook
# Inclui: vazio, "0", "N/A", e prefixo "SEM-SN-" gerado pelo script de coleta
INTERNAL_DISPLAY_SERIAL_PREFIXES = ("sem-sn-",)

# ==============================================================================
# SERIAIS INVÁLIDOS — Validação de periféricos (monitores, impressoras)
# ==============================================================================
# Placeholders comuns de serial ausente/inválido (normalizados para MINÚSCULAS)
# Usado em parser.py para validação de monitores e impressoras
# O parser faz .lower() antes de comparar, então os valores aqui devem ser lowercase
SERIAIS_INVALIDOS = {
    "", "0", "n/a", "na", "none", "null", "unknown", "desconhecido",
    "to be filled by o.e.m.", "default string", "123456789", "00000000",
    "sem série", "sem serie", "sem sn", "s/n", "sn"
}

# ==============================================================================
# IMPRESSORAS VIRTUAIS DO WINDOWS — REQ 3: CLASSIFICAÇÃO AUTOMÁTICA
# ==============================================================================
# Nomes (parciais, case-insensitive) que identificam impressoras virtuais
# Estas NÃO entram nos KPIs principais de impressoras físicas
IMPRESSORAS_VIRTUAIS_KEYWORDS = [
    "microsoft print to pdf",
    "microsoft xps document writer",
    "onenote",
    "fax",
    "send to onenote",
    "bullzip pdf printer",
    "cutepdf",
    "dopdf",
    "pdfcreator",
    "pdf24",
    "adobe pdf",
    "foxit pdf",
    "nitro pdf",
    "wondershare pdf",
    "smallpdf",
    "pdf printer",
    "virtual printer",
    "print to file",
]

# ==============================================================================
# CONFIGURAÇÕES DO INVENTÁRIO GB — PERIFÉRICOS
# ==============================================================================
DRIVE_FOLDER_ID_GB_PERIFERICOS = os.getenv("DRIVE_FOLDER_ID_GB_PERIFERICOS", "19LF-SGi7TZ2dEA3FjiyOoGMK0O93DIGJ")