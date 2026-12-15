import re
from datetime import datetime, timedelta
import math
import pytz
import pandas as pd
import streamlit as st
import config

# Fuso horário de Brasília
TZ_BR = pytz.timezone("America/Sao_Paulo")

# ==============================================================================
# CONSTANTES DE VALIDAÇÃO DE PERIFÉRICOS
# ==============================================================================
SERIAIS_INVALIDOS = {
    "", "0", "n/a", "na", "-", "--", "null", "none",
    "sem série", "sem serie", "sem sn", "s/n", "sn"
}

# ==============================================================================
# FUNÇÃO UTILITÁRIA: SANITIZAÇÃO DE VALORES
# ==============================================================================
def sanitizar_valor(valor):
    """
    Remove caracteres de controle ilegais do openpyxl de uma string.
    Preserva emojis e caracteres Unicode válidos.
    """
    if not valor or not isinstance(valor, str):
        return valor

    illegal_char_regex = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]')
    return illegal_char_regex.sub('', valor)

# ==============================================================================
# FUNÇÕES AUXILIARES PARA REQ 2 E REQ 4
# ==============================================================================
def extrair_codigo_local(local_str):
    """
    Extrai o código numérico do campo Local (ex: '14120' de '14120 – ARPEL SBC').
    Retorna string vazia se não encontrar padrão numérico no início.
    """
    if not local_str or not isinstance(local_str, str):
        return ""
    match = re.match(r'^(\d+)\s*[–-]', local_str.strip())
    return match.group(1) if match else ""

def extrair_prefixo_hostname(hostname):
    """
    Extrai o prefixo numérico do Nome_Computador (ex: '14353' de '14353-ESTOQUE').
    Retorna string vazia se não começar com dígitos.
    """
    if not hostname or not isinstance(hostname, str):
        return ""
    match = re.match(r'^(\d+)', hostname.strip())
    return match.group(1) if match else ""

def verificar_divergencia_local(local, nome_computador):
    """
    REQ 2: Compara código do Local com prefixo do Hostname.
    Retorna True se ambos existirem e forem diferentes.
    """
    cod_local = extrair_codigo_local(local)
    pref_host = extrair_prefixo_hostname(nome_computador)
    return bool(cod_local and pref_host and cod_local != pref_host)

def classificar_saude_parque(data_snapshot):
    """
    REQ 4: Classifica saúde da máquina baseada na idade do snapshot.
    Retorna: 'Ativo', 'Atencao', 'Offline'
    Compatível com datetime.datetime (naive/aware) e pd.Timestamp.
    """
    if not data_snapshot or pd.isna(data_snapshot):
        return "Offline"
    
    # Normaliza para pd.Timestamp timezone-aware (America/Sao_Paulo)
    if isinstance(data_snapshot, pd.Timestamp):
        ts = data_snapshot
    else:
        # datetime.datetime ou outro tipo
        ts = pd.Timestamp(data_snapshot)
    
    # Garante timezone-aware em America/Sao_Paulo
    if ts.tz is None:
        ts = ts.tz_localize(TZ_BR)
    elif str(ts.tz) != str(TZ_BR):
        ts = ts.tz_convert(TZ_BR)
    
    agora = pd.Timestamp.now(tz=TZ_BR)
    diff_horas = (agora - ts).total_seconds() / 3600
    
    if diff_horas <= config.SAUDE_LIMITE_ATIVO_HORAS:
        return "Ativo"
    elif diff_horas <= config.SAUDE_LIMITE_ATENCAO_HORAS:
        return "Atencao"
    else:
        return "Offline"

def get_saude_badge(saude):
    """Retorna configuração de badge para o status de saúde."""
    badges = {
        "Ativo": {"label": "🟢 Ativo", "cor": "verde"},
        "Atencao": {"label": "🟡 Atenção", "cor": "amarelo"},
        "Offline": {"label": "🔴 Offline", "cor": "vermelho"},
    }
    return badges.get(saude, badges["Offline"])

def classificar_impressora(nome_impressora):
    """
    REQ 3: Classifica impressora como 'Fisica' ou 'Virtual'.
    Baseia-se em palavras-chave no nome (case-insensitive).
    """
    if not nome_impressora or not isinstance(nome_impressora, str):
        return "Fisica"  # Default seguro
    
    nome_lower = nome_impressora.lower().strip()
    for kw in config.IMPRESSORAS_VIRTUAIS_KEYWORDS:
        if kw in nome_lower:
            return "Virtual"
    return "Fisica"

# ==============================================================================
# PARSER DE SNAPSHOTS DO DRIVE
# ==============================================================================
def arredondar_ram(memoria_ram_texto):
    if not memoria_ram_texto or pd.isna(memoria_ram_texto):
        return -1.0
    try:
        memoria_str = str(memoria_ram_texto).replace("GB", "").replace("gb", "").strip()
        memoria_str = memoria_str.replace(",", ".")
        memoria_float = float(memoria_str)
        if memoria_float <= 0:
            return -1.0
        return math.ceil(memoria_float)
    except (ValueError, AttributeError):
        return -1.0

def parsear_data_geracao(texto, data_fallback_drive):
    match = re.search(r"Gerado em:\s*(\d{2}/\d{2}/\d{4}\s+\d{2}:\d{2}:\d{2})", texto, re.IGNORECASE)
    if match:
        try:
            data_str = match.group(1)
            dt = datetime.strptime(data_str, "%d/%m/%Y %H:%M:%S")
            return TZ_BR.localize(dt)
        except ValueError:
            pass
    if data_fallback_drive:
        try:
            data_str = data_fallback_drive.replace('Z', '+00:00')
            dt_utc = datetime.fromisoformat(data_str)
            return dt_utc.astimezone(TZ_BR)
        except Exception:
            pass
    return TZ_BR.localize(datetime(1970, 1, 1))

def parsear_snapshot(conteudo, nome_arquivo, data_modificacao_drive):
    """
    Faz o parsing de um único arquivo de snapshot.
    REQ 1: Extrai RustDesk, AnyDesk, TeamViewer do bloco [SUPORTE]
    REQ 2: Calcula flag divergencia_local
    REQ 4: Calcula status de saúde (saude_parque)
    """
    linhas = conteudo.splitlines()

    dados = {
        "Nome_Arquivo": nome_arquivo,
        "Local": "",
        "Usuario": "",
        "Nome_Computador": "",
        "Modelo_Sistema": "",
        "Processador": "",
        "Memoria_RAM": "",
        "Memoria_RAM_GB": -1.0,
        "Windows": "",
        "ID": "",
        "AnyDesk": "",
        "TeamViewer": "",
        "RustDesk": "",              # REQ 1: Novo campo
        "Data_Snapshot": parsear_data_geracao(conteudo, data_modificacao_drive),
        # Campos derivados
        "divergencia_local": False,  # REQ 2
        "saude_parque": "Offline",   # REQ 4
    }

    secao_atual = None

    for linha in linhas:
        linha = linha.strip()
        if not linha or linha.startswith("="):
            continue

        linha_upper = linha.upper()
        if linha_upper == "[ID]":
            secao_atual = "ID"
            continue
        elif linha_upper == "[HARDWARE]":
            secao_atual = "HARDWARE"
            continue
        elif linha_upper == "[SUPORTE]":
            secao_atual = "SUPORTE"
            continue
        elif "PERIFÉRICOS" in linha_upper or "PERIFERICOS" in linha_upper:
            secao_atual = "PERIFERICOS"
            continue

        if ":" in linha:
            chave, valor = linha.split(":", 1)
            chave = chave.strip().replace(" ", "_").upper()
            valor = valor.strip()

            chave_normalizada = re.sub(r'[_\s]*\([^)]*\)', '', chave).strip()
            valor_sanitizado = sanitizar_valor(valor)

            if secao_atual == "ID":
                if chave_normalizada == "LOCAL":
                    dados["Local"] = valor_sanitizado
                elif chave_normalizada in ("USUARIO", "USUÁRIO"):
                    dados["Usuario"] = valor_sanitizado

            elif secao_atual == "HARDWARE":
                if chave_normalizada == "NOME_COMPUTADOR":
                    dados["Nome_Computador"] = valor_sanitizado
                elif chave_normalizada == "MODELO_SISTEMA":
                    dados["Modelo_Sistema"] = valor_sanitizado
                elif chave_normalizada == "PROCESSADOR":
                    dados["Processador"] = valor_sanitizado
                elif chave_normalizada == "MEMORIA_RAM":
                    dados["Memoria_RAM"] = valor_sanitizado
                    dados["Memoria_RAM_GB"] = arredondar_ram(valor_sanitizado)
                elif chave_normalizada == "WINDOWS":
                    dados["Windows"] = valor_sanitizado
                elif chave_normalizada == "ID":
                    dados["ID"] = valor_sanitizado

            elif secao_atual == "SUPORTE":
                if chave_normalizada == "ANYDESK":
                    dados["AnyDesk"] = valor_sanitizado
                elif chave_normalizada == "TEAMVIEWER":
                    dados["TeamViewer"] = valor_sanitizado
                elif chave_normalizada == "RUSTDESK":           # REQ 1
                    dados["RustDesk"] = valor_sanitizado

    # REQ 2: Verificação de divergência Local × Hostname
    dados["divergencia_local"] = verificar_divergencia_local(dados["Local"], dados["Nome_Computador"])

    # REQ 4: Classificação de saúde do parque
    dados["saude_parque"] = classificar_saude_parque(dados["Data_Snapshot"])

    return dados

def processar_todos_snapshots(lista_snapshots_brutos):
    snapshots_parseados = []
    for snap in lista_snapshots_brutos:
        try:
            dados = parsear_snapshot(snap["conteudo"], snap["nome_arquivo"], snap["data_modificacao_drive"])
            if dados and dados["ID"]:
                snapshots_parseados.append(dados)
        except Exception as e:
            st.warning(f"⚠️ Erro ao processar o arquivo {snap.get('nome_arquivo', 'Desconhecido')}: {e}")

    if not snapshots_parseados:
        return pd.DataFrame(), []

    df = pd.DataFrame(snapshots_parseados)
    df = df.sort_values(by="Data_Snapshot", ascending=False)

    log_duplicatas = []
    df_antes = len(df)
    df_final = df.drop_duplicates(subset=["ID"], keep="first")
    df_depois = len(df_final)

    if df_antes > df_depois:
        duplicatas = df[df.duplicated(subset=["ID"], keep="first")]
        for _, row in duplicatas.iterrows():
            log_duplicatas.append(
                f"Descartado (Duplicata de ID): {row['Nome_Arquivo']} (ID: {row['ID']}) - "
                f"Data: {row['Data_Snapshot'].strftime('%d/%m/%Y %H:%M')} "
                f"(Mantido: snapshot mais recente)"
            )

    df_final["Data_Snapshot_Str"] = df_final["Data_Snapshot"].dt.strftime("%d/%m/%Y %H:%M").fillna('Sem Info')

    colunas_ordem = [
        "Local", "Usuario", "Nome_Computador", "Modelo_Sistema", "Processador",
        "Memoria_RAM", "Memoria_RAM_GB", "Windows", "ID", "RustDesk", "AnyDesk", "TeamViewer",  # REQ 1: RustDesk antes
        "Data_Snapshot", "Data_Snapshot_Str", "Nome_Arquivo",
        "divergencia_local", "saude_parque"  # REQ 2, REQ 4
    ]

    for col in colunas_ordem:
        if col not in df_final.columns:
            df_final[col] = "" if col not in ["divergencia_local", "Memoria_RAM_GB"] else (False if col == "divergencia_local" else -1.0)

    df_final = df_final[colunas_ordem]
    df_final = df_final.reset_index(drop=True)

    return df_final, log_duplicatas

# ==============================================================================
# PARSER DE PERIFÉRICOS — REQ 3: ID_Unico, IMPRESSORAS FÍSICAS/VIRTUAIS, POS
# ==============================================================================
def _eh_notebook(modelo_sistema):
    """Verifica se o modelo do sistema corresponde a um notebook/laptop."""
    if not modelo_sistema or not isinstance(modelo_sistema, str):
        return False
    modelo_lower = modelo_sistema.lower().strip()
    for kw in config.NOTEBOOK_MODEL_KEYWORDS:
        if kw in modelo_lower:
            return True
    return False


def _eh_tela_interna_notebook(modelo_monitor, serial_monitor, id_unico_monitor, is_notebook):
    """Verifica se o monitor é uma tela interna embutida de notebook."""
    if not is_notebook:
        return False
    
    # Normaliza modelo do monitor
    modelo_norm = (modelo_monitor or "").lower().strip()
    if modelo_norm not in config.INTERNAL_DISPLAY_MODELS:
        return False
    
    # Verifica serial/ID_Unico inválido/ausente
    serial_check = (serial_monitor or "").strip().lower()
    id_unico_check = (id_unico_monitor or "").strip().lower()
    
    # Serial inválido: vazio, "0", "n/a", ou iniciando com "sem-sn-"
    serial_invalido = (
        serial_check in config.SERIAIS_INVALIDOS or
        any(serial_check.startswith(p) for p in config.INTERNAL_DISPLAY_SERIAL_PREFIXES)
    )
    id_unico_invalido = (
        id_unico_check in config.SERIAIS_INVALIDOS or
        any(id_unico_check.startswith(p) for p in config.INTERNAL_DISPLAY_SERIAL_PREFIXES)
    )
    
    # Considera tela interna se AMBOS serial E id_unico forem inválidos/ausentes
    return serial_invalido and id_unico_invalido


def parsear_monitores_do_snapshot(conteudo, local, usuario, data_snapshot, modelo_sistema=""):
    """
    REQ 3: Prioriza ID_Unico sobre Numero_de_Serie para evitar falsos duplicados.
    Extrai também o campo ID_Unico (ex: SEM-SN-D09466ACE2D1-M1).
    REQ 5: Detecta notebooks e marca telas internas embutidas.
    """
    monitores = []

    is_notebook = _eh_notebook(modelo_sistema)

    match_monitores = re.search(
        r'PERIF[ÉE]RICOS\s*[-—]\s*MONITORES\s*\n\s*={5,}\s*\n(.*?)(?=\n\s*={5,}\s*\n|\Z)',
        conteudo,
        re.DOTALL | re.IGNORECASE
    )

    if not match_monitores:
        return monitores

    conteudo_monitores = match_monitores.group(1)

    monitores_matches = re.finditer(
        r'Monitor\s+\d+:\s*\n(.*?)(?=\n\s*Monitor\s+\d+:|\Z)',
        conteudo_monitores,
        re.DOTALL
    )

    for match in monitores_matches:
        bloco_monitor = match.group(1)

        modelo_match = re.search(r'Modelo\s*:\s*(.+)', bloco_monitor)
        modelo = modelo_match.group(1).strip() if modelo_match else ""

        # REQ 3: Prioriza ID_Unico (mais confiável que Nº de Série)
        id_unico_match = re.search(r'ID[_\s]?Unico\s*:\s*(.+)', bloco_monitor, re.IGNORECASE)
        id_unico = id_unico_match.group(1).strip() if id_unico_match else ""

        # Fallback para Nº de Série (compatibilidade)
        serial_match = re.search(r'N[º°\.]?\s*de\s*S[ée]rie\s*:\s*(.+)', bloco_monitor)
        serial = serial_match.group(1).strip() if serial_match else ""

        # SANITIZAÇÃO
        modelo = sanitizar_valor(modelo)
        id_unico = sanitizar_valor(id_unico)
        serial = sanitizar_valor(serial)

        # Validação: usa ID_Unico se válido, senão serial
        identificador = id_unico if id_unico and id_unico.strip().lower() not in SERIAIS_INVALIDOS else serial
        identificador_normalizado = identificador.strip().lower() if isinstance(identificador, str) else ""

        if modelo and identificador_normalizado not in SERIAIS_INVALIDOS:
            is_monitor_interno = _eh_tela_interna_notebook(modelo, serial, id_unico, is_notebook)
            monitores.append({
                "Local": local,
                "Usuario": usuario,
                "Modelo_Monitor": modelo,
                "Serial_Monitor": serial,           # Mantido para referência
                "ID_Unico_Monitor": id_unico,       # REQ 3: Novo campo prioritário
                "Identificador_Unico": identificador, # Campo unificado para deduplicação
                "Data_Snapshot": data_snapshot,
                "is_notebook": is_notebook,         # REQ 5: Estação é notebook
                "is_monitor_interno_notebook": is_monitor_interno  # REQ 5: Monitor é tela interna
            })

    return monitores

def parsear_impressoras_do_snapshot(conteudo, local, data_snapshot):
    """
    REQ 3: Classifica e separa impressoras virtuais das físicas.
    Extrai também dispositivos POS brutos da seção IMPRESSORAS DETECTADAS.
    """
    impressoras = []
    dispositivos_pos = []  # REQ 3: Dispositivos POS/PDV

    match_impressoras = re.search(
        r'PERIF[ÉE]RICOS\s*[-—]\s*IMPRESSORAS\s*\n\s*={5,}\s*\n(.*?)(?=\n\s*(?:PERIF[ÉE]RICOS\s*[-—]|\Z))',
        conteudo,
        re.DOTALL | re.IGNORECASE
    )

    if not match_impressoras:
        return impressoras, dispositivos_pos

    conteudo_impressoras = match_impressoras.group(1)

    # REQ 3: Extrai subseção "Dispositivos POS brutos" se existir
    pos_match = re.search(
        r'Dispositivos\s+POS\s+brutos\s*\n\s*={5,}\s*\n(.*?)(?=\n\s*={5,}\s*\n|\Z)',
        conteudo_impressoras,
        re.DOTALL | re.IGNORECASE
    )
    if pos_match:
        pos_conteudo = pos_match.group(1)
        # Parseia cada linha de dispositivo POS
        for linha in pos_conteudo.splitlines():
            linha = linha.strip()
            if linha and not linha.startswith("="):
                dispositivos_pos.append({
                    "Local": local,
                    "Dispositivo_POS": sanitizar_valor(linha),
                    "Data_Snapshot": data_snapshot
                })

    impressoras_matches = re.finditer(
        r'Impressora\s+\d+:\s*\n(.*?)(?=\n\s*(?:Impressora\s+\d+:|Dispositivos\s+POS\s+brutos|={5,}|\Z))',
        conteudo_impressoras,
        re.DOTALL | re.IGNORECASE
    )

    for match in impressoras_matches:
        bloco_impressora = match.group(1)

        nome_match = re.search(r'Nome\s*:\s*([^\n]+)', bloco_impressora)
        nome = nome_match.group(1).strip() if nome_match else ""

        # Captura apenas até o final da linha: usa [ \t]* (espaço/tab) após os dois pontos para não cruzar newlines
        serial_match = re.search(r'Serial\s*(?:\([^)]+\))?\s*:[ \t]*([^\n]*)', bloco_impressora)
        serial = serial_match.group(1).strip() if serial_match else ""

        modelo_match = re.search(r'Modelo\s*(?:\([^)]+\))?\s*:\s*([^\n]+)', bloco_impressora)
        modelo = modelo_match.group(1).strip() if modelo_match else ""

        ip_match = re.search(r'IP\s*:\s*([^\n]*)', bloco_impressora)
        ip = ip_match.group(1).strip() if ip_match else ""

        # SANITIZAÇÃO
        nome = sanitizar_valor(nome)
        serial = sanitizar_valor(serial)
        modelo = sanitizar_valor(modelo)
        ip = sanitizar_valor(ip)

        serial_normalizado = serial.strip().lower() if isinstance(serial, str) else ""
        if serial_normalizado in SERIAIS_INVALIDOS:
            continue

        if nome:
            # REQ 3: Classificação automática Física vs Virtual
            tipo_impressora = classificar_impressora(nome)
            
            impressoras.append({
                "Local": local,
                "Nome_Impressora": nome,
                "Modelo_Impressora": modelo,
                "Serial_Impressora": serial,
                "IP_Impressora": ip,
                "Tipo_Impressora": tipo_impressora,  # REQ 3: "Fisica" ou "Virtual"
                "Data_Snapshot": data_snapshot
            })

    return impressoras, dispositivos_pos

def processar_perifericos(lista_snapshots_brutos):
    todos_monitores = []
    todas_impressoras = []
    todos_dispositivos_pos = []  # REQ 3

    if not lista_snapshots_brutos:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

    for snap in lista_snapshots_brutos:
        try:
            dados_basicos = parsear_snapshot(snap["conteudo"], snap["nome_arquivo"], snap["data_modificacao_drive"])

            if not dados_basicos or not dados_basicos["ID"]:
                continue

            local = dados_basicos["Local"]
            usuario = dados_basicos["Usuario"]
            data_snapshot = dados_basicos["Data_Snapshot"]

            modelo_sistema = dados_basicos.get("Modelo_Sistema", "")
            monitores = parsear_monitores_do_snapshot(snap["conteudo"], local, usuario, data_snapshot, modelo_sistema)
            todos_monitores.extend(monitores)

            impressoras, dispositivos_pos = parsear_impressoras_do_snapshot(snap["conteudo"], local, data_snapshot)
            todas_impressoras.extend(impressoras)
            todos_dispositivos_pos.extend(dispositivos_pos)

        except Exception as e:
            st.warning(f"⚠️ Erro ao processar periféricos do arquivo {snap.get('nome_arquivo', 'Desconhecido')}: {e}")

    # Processa Monitores
    df_monitores = pd.DataFrame()
    if todos_monitores:
        df_monitores = pd.DataFrame(todos_monitores)
        if not df_monitores.empty and 'Data_Snapshot' in df_monitores.columns:
            df_monitores = df_monitores.sort_values(by="Data_Snapshot", ascending=False)
            # REQ 3: Deduplicação por Identificador_Unico (prioriza ID_Unico)
            if 'Identificador_Unico' in df_monitores.columns:
                df_monitores = df_monitores.drop_duplicates(subset=["Identificador_Unico"], keep="first")
            df_monitores["Data_Snapshot_Str"] = df_monitores["Data_Snapshot"].dt.strftime("%d/%m/%Y %H:%M").fillna('Sem Info')
            df_monitores = df_monitores.reset_index(drop=True)

    # Processa Impressoras
    df_impressoras = pd.DataFrame()
    if todas_impressoras:
        df_impressoras = pd.DataFrame(todas_impressoras)
        if not df_impressoras.empty and 'Data_Snapshot' in df_impressoras.columns:
            df_impressoras = df_impressoras.sort_values(by="Data_Snapshot", ascending=False)
            if 'Serial_Impressora' in df_impressoras.columns:
                df_impressoras = df_impressoras.drop_duplicates(subset=["Serial_Impressora"], keep="first")
            df_impressoras["Data_Snapshot_Str"] = df_impressoras["Data_Snapshot"].dt.strftime("%d/%m/%Y %H:%M").fillna('Sem Info')
            df_impressoras = df_impressoras.reset_index(drop=True)

    # Processa Dispositivos POS - REQ 3
    df_pos = pd.DataFrame()
    if todos_dispositivos_pos:
        df_pos = pd.DataFrame(todos_dispositivos_pos)
        if not df_pos.empty and 'Data_Snapshot' in df_pos.columns:
            df_pos = df_pos.sort_values(by="Data_Snapshot", ascending=False)
            df_pos["Data_Snapshot_Str"] = df_pos["Data_Snapshot"].dt.strftime("%d/%m/%Y %H:%M").fillna('Sem Info')
            df_pos = df_pos.reset_index(drop=True)

    return df_monitores, df_impressoras, df_pos

# ==============================================================================
# PARSER DO INVENTÁRIO GB (MANTIDO)
# ==============================================================================
def parsear_data_iso(data_str):
    if pd.isna(data_str) or not isinstance(data_str, str):
        return pd.NaT
    data_str = data_str.strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}$", data_str):
        try:
            return pd.to_datetime(data_str, format="%Y-%m-%d")
        except ValueError:
            pass
    if re.match(r"^\d{2}/\d{2}/\d{4}$", data_str):
        try:
            return pd.to_datetime(data_str, format="%d/%m/%Y")
        except ValueError:
            pass
    try:
        return pd.to_datetime(data_str, dayfirst=True)
    except Exception:
        return pd.NaT

def processar_planilha_gb(df_bruto):
    if df_bruto.empty:
        return pd.DataFrame()

    df = df_bruto.copy()

    pdv_col = next((col for col in df.columns if 'pdv' in col.lower()), None)
    if pdv_col:
        df['Codigo_BPCS'] = df[pdv_col].astype(str).str.strip()
        df['Local'] = df['Codigo_BPCS'].map(config.MAPEAMENTO_BPCS_LOCAL).fillna('Desconhecido')
    else:
        df['Codigo_BPCS'] = ''
        df['Local'] = 'Desconhecido'

    tipo_col = next((col for col in df.columns if 'tipo' in col.lower()), None)
    if tipo_col:
        df['Tipo_Equipamento'] = df[tipo_col].astype(str).str.strip()
        df['Tipo_Equipamento'] = df['Tipo_Equipamento'].replace(['', 'nan', 'NaN', 'N/A', 'n/a'], 'Outros')
    else:
        df['Tipo_Equipamento'] = 'Outros'

    nome_col = next((col for col in df.columns if 'dispositivo' in col.lower() or ('nome' in col.lower() and 'pdv' not in col.lower())), None)
    if nome_col:
        df['Nome_Dispositivo'] = df[nome_col].astype(str).str.strip()
        df['Nome_Dispositivo'] = df['Nome_Dispositivo'].replace(['', 'nan', 'NaN', 'N/A', 'n/a'], '')
    else:
        df['Nome_Dispositivo'] = ''

    data_col = next((col for col in df.columns if 'garantia' in col.lower() and 'termino' in col.lower()), None)
    if not data_col:
        data_col = next((col for col in df.columns if 'garantia' in col.lower()), None)

    if data_col:
        df['Data_Garantia'] = df[data_col].apply(parsear_data_iso)
        hoje = pd.Timestamp.now(tz=TZ_BR).normalize()
        if df['Data_Garantia'].dt.tz is None:
            df['Data_Garantia'] = df['Data_Garantia'].dt.tz_localize(TZ_BR)
        df['Dias_Restantes'] = (df['Data_Garantia'] - hoje).dt.days
    else:
        df['Data_Garantia'] = pd.NaT
        df['Dias_Restantes'] = -1

    def get_status_garantia(dias):
        if pd.isna(dias):
            return "⚪ Sem Info"
        if dias < 0:
            return "🔴 Vencida"
        if dias <= config.DIAS_LIMITE_GARANTIA_PROXIMA:
            return "🟡 Próxima do Vencimento"
        return "🟢 Válida"

    df['Status_Garantia'] = df['Dias_Restantes'].apply(get_status_garantia)
    df['Data_Garantia_Str'] = df['Data_Garantia'].dt.strftime('%d/%m/%Y').fillna('Sem Info')

    return df

# ==============================================================================
# PARSER DE CELULARES ADMINISTRATIVOS (MANTIDO)
# ==============================================================================
def _extrair_responsavel(nome_dispositivo):
    if not nome_dispositivo or not isinstance(nome_dispositivo, str):
        return ""
    if " - " in nome_dispositivo:
        return nome_dispositivo.split(" - ", 1)[1].strip()
    return ""

def _extrair_ipv4(ip_local):
    if not ip_local or not isinstance(ip_local, str):
        return ""
    match = re.search(r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b', ip_local)
    return match.group(0) if match else ""

def parsear_data_envio(data_str):
    if pd.isna(data_str) or not isinstance(data_str, str):
        return pd.NaT
    data_str = data_str.strip().replace(", ", " ").replace(",", " ")
    for fmt in ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%Y"):
        try:
            return TZ_BR.localize(datetime.strptime(data_str, fmt))
        except ValueError:
            continue
    return pd.NaT

def processar_planilha_celulares(df_bruto):
    if df_bruto.empty:
        return pd.DataFrame()

    df = df_bruto.copy()

    id_col = next((col for col in df.columns if col.strip().lower() in ('identificação', 'identificacao')), None)
    if not id_col:
        id_col = next((col for col in df.columns if 'identifica' in col.lower()), None)

    if id_col:
        df['Codigo_BPCS'] = df[id_col].astype(str).str.strip()
        df['Codigo_BPCS'] = df['Codigo_BPCS'].replace(['', 'nan', 'NaN', 'N/A', 'n/a'], '')
        df['Local'] = df['Codigo_BPCS'].map(config.MAPEAMENTO_BPCS_LOCAL).fillna('Desconhecido')
    else:
        df['Codigo_BPCS'] = ''
        df['Local'] = 'Desconhecido'

    nome_col = next((col for col in df.columns if 'dispositivo' in col.lower()), None)
    if nome_col:
        df['Nome_Dispositivo'] = df[nome_col].astype(str).str.strip()
        df['Nome_Dispositivo'] = df['Nome_Dispositivo'].replace(['', 'nan', 'NaN', 'N/A', 'n/a'], '')
    else:
        df['Nome_Dispositivo'] = ''

    df['Responsavel'] = df['Nome_Dispositivo'].apply(_extrair_responsavel)

    def _coluna_texto(col, padrao=''):
        if col:
            return (
                df[col].astype(str).str.strip()
                .replace(['', 'nan', 'NaN', 'N/A', 'n/a', 'None', 'none'], padrao)
                .apply(sanitizar_valor)
            )
        return pd.Series([padrao] * len(df), index=df.index)

    modelo_col = next((col for col in df.columns if col.strip().lower() == 'modelo'), None)
    imei_col = next((col for col in df.columns if 'imei' in col.lower()), None)
    serial_col = next((col for col in df.columns if 'série' in col.lower() or 'serie' in col.lower()), None)
    politica_col = next((col for col in df.columns if 'politic' in col.lower() or 'polític' in col.lower()), None)
    versao_col = next((col for col in df.columns if 'versão' in col.lower() or 'versao' in col.lower()), None)
    status_inv_col = next((col for col in df.columns if 'status' in col.lower() and 'invent' in col.lower()), None)
    ip_col = next((col for col in df.columns if 'ip local' in col.lower()), None)
    hostname_col = next((col for col in df.columns if 'hostname' in col.lower()), None)

    df['Modelo'] = _coluna_texto(modelo_col)
    df['IMEI'] = _coluna_texto(imei_col)
    df['Serial'] = _coluna_texto(serial_col)
    df['Politica'] = _coluna_texto(politica_col, 'Sem Política')
    df['Versao_SO'] = _coluna_texto(versao_col)
    df['Status_Inventario'] = _coluna_texto(status_inv_col, 'Sem Info')
    df['IP_Local'] = _coluna_texto(ip_col).apply(_extrair_ipv4)
    df['Hostname'] = _coluna_texto(hostname_col)

    data_col = next((col for col in df.columns if 'ultimo envio' in col.lower() or 'último envio' in col.lower()), None)
    if data_col:
        df['Data_Ultimo_Envio'] = df[data_col].apply(parsear_data_envio)
    else:
        df['Data_Ultimo_Envio'] = pd.to_datetime(pd.Series([pd.NaT] * len(df), index=df.index))

    df['Data_Ultimo_Envio'] = pd.to_datetime(df['Data_Ultimo_Envio'], errors='coerce')
    if df['Data_Ultimo_Envio'].dt.tz is None:
        df['Data_Ultimo_Envio'] = df['Data_Ultimo_Envio'].dt.tz_localize(TZ_BR)

    hoje = pd.Timestamp.now(tz=TZ_BR).normalize()
    df['Dias_Sem_Comunicacao'] = (hoje - df['Data_Ultimo_Envio']).dt.days

    if not data_col:
        dias_col = next((col for col in df.columns if 'dias sem comunica' in col.lower()), None)
        if dias_col:
            df['Dias_Sem_Comunicacao'] = pd.to_numeric(df[dias_col], errors='coerce')

    def get_status_comunicacao(dias):
        if pd.isna(dias):
            return "⚪ Sem Info"
        if dias > config.DIAS_LIMITE_ATRASO:
            return "🔴 Desatualizado"
        return "🟢 OK"

    df['Status_Comunicacao'] = df['Dias_Sem_Comunicacao'].apply(get_status_comunicacao)
    df['Data_Ultimo_Envio_Str'] = df['Data_Ultimo_Envio'].dt.strftime('%d/%m/%Y %H:%M').fillna('Sem Info')

    df = df.sort_values(by="Data_Ultimo_Envio", ascending=False, na_position='last')

    colunas_ordem = [
        "Status_Comunicacao", "Local", "Codigo_BPCS", "Responsavel",
        "Nome_Dispositivo", "Modelo", "IMEI", "Serial", "Politica",
        "Versao_SO", "Status_Inventario", "Dias_Sem_Comunicacao",
        "Data_Ultimo_Envio", "Data_Ultimo_Envio_Str", "IP_Local", "Hostname"
    ]

    for col in colunas_ordem:
        if col not in df.columns:
            df[col] = ""

    df = df[colunas_ordem]

    return df.reset_index(drop=True)