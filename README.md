# 🖥️ Dashboard de Inventário de TI — CP Fani

> Painel de controle interativo para o **inventário de hardware, periféricos, suporte remoto e saúde do parque** de toda a rede da **CP Fani**.
> O dashboard lê os snapshots gerados pelo script de coleta (**Setup_CPFANI v6.5.0+**), consolida tudo em um inventário unificado e entrega visualizações em tempo real para decisões rápidas de upgrade, suporte remoto e manutenção preventiva.

![Versão](https://img.shields.io/badge/versão-3.2.0-2563EB) ![Status](https://img.shields.io/badge/status-produção-10B981) ![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-FF4B4B?logo=streamlit&logoColor=white) ![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white) ![pandas](https://img.shields.io/badge/pandas-2.2+-150458?logo=pandas&logoColor=white) ![Plotly](https://img.shields.io/badge/Plotly-5.22+-0F5B99?logo=plotly&logoColor=white) ![Google Drive](https://img.shields.io/badge/Google%20Drive-API%20v3-4285F4?logo=googledrive&logoColor=white)

---

## 📑 Sumário

- [✨ Funcionalidades](#-funcionalidades)
- [🏗️ Arquitetura e Fluxo de Dados](#-arquitetura-e-fluxo-de-dados)
- [🛠️ Stack Tecnológica](#-stack-tecnológica)
- [📋 Pré-requisitos](#-pré-requisitos)
- [🚀 Instalação](#-instalação)
- [⚙️ Configuração (.env)](#-configuração-env)
- [▶️ Como Executar](#-como-executar)
- [📂 Estrutura do Projeto](#-estrutura-do-projeto)
- [📄 Formato do Snapshot (v6.5.0)](#-formato-do-snapshot-v650)
- [🔁 Regra de Deduplicação](#-regra-de-deduplicação)
- [☁️ Fontes de Dados](#-fontes-de-dados)
- [🎨 Identidade Visual Enterprise Dark](#-identidade-visual-enterprise-dark)
- [🔄 Atualização dos Dados](#-atualização-dos-dados)
- [🔒 Segurança](#-segurança)
- [🧭 Changelog](#-changelog)
- [❓ Troubleshooting](#-troubleshooting)
- [🤝 Contribuições](#-contribuições)
- [📞 Contato](#-contato)

---

## ✨ Funcionalidades

### 🖥️ Visão Geral & Estações (NOVA ABA PRINCIPAL)
- ✅ **KPIs superiores**: Total de Estações, Ativas (≤48h), Atenção/Offline, Monitores Únicos, Impressoras Físicas, Divergências de Unidade
- ✅ **Tabela principal** com destaque para **RustDesk** e **AnyDesk** (suporte remoto prioritário)
- ✅ **Ficha Técnica detalhada** ao clicar em qualquer estação:
  - Hardware completo (CPU, RAM, Modelo, SO, Hardware ID)
  - **Botões de ação rápida**: `rustdesk://<ID>` e `anydesk:<ID>` para conexão direta
  - **Cópia com 1 clique** dos IDs RustDesk e AnyDesk
  - TeamViewer mantido como campo secundário
  - Monitores com **ID_Unico** prioritário (evita falsos duplicados)
  - Impressoras classificadas (Física vs Virtual)
  - Dispositivos POS/PDV detectados
  - Adaptadores de rede (placeholder para futura expansão)

### 💻 Computadores Boticário (ABA RESTAURADA — Inventário Clássico)
- ✅ **KPIs clássicos**: Total de Computadores, RAM < 8GB (Alerta), Processadores AMD/Intel, Snapshot + Antigo
- ✅ **Filtros dedicados**: Unidade/Loja, Usuário, Sistema Operacional, Processador (busca parcial), Busca Global (Hostname, Serial, RustDesk, AnyDesk, TeamViewer)
- ✅ **Gráficos interativos (Plotly)**: Barras por Unidade, Top 10 Processadores (horizontal), Pizza Distribuição Windows
- ✅ **Tabela completa estilo legado**: Status (🟢 OK / 🔴 Desatualizado), Local, Usuário, Hostname, Modelo, Processador, Memória RAM, Status RAM (✅ OK / ⚠️ Baixa / 🔴 Erro Parsing), Windows, Hardware ID, RustDesk, AnyDesk, TeamViewer, Último Snapshot
- ✅ **Exportação CSV/Excel** com dados filtrados
- ✅ **Alinhamento visual Enterprise Dark** (cards `#161920`, bordas `#252A34`, destaque `#2563EB`)
- ✅ **Restaurado do histórico Git** (versão pré-rebranding commit 5ddc103) preservando identidade e usabilidade originais

### 🖥️ Monitores (ABA DEDICADA)
- ✅ Inventário completo com **ID_Unico** como identificador primário (ex: `SEM-SN-D09466ACE2D1-M1`)
- ✅ Fallback para Nº de Série legado quando ID_Unico não disponível
- ✅ Deduplicação inteligente pelo Identificador Unificado
- ✅ Filtros por Local e busca global (Modelo, Serial, ID_Unico, Usuário)
- ✅ **Filtro automático de telas internas de notebooks**: Detecção inteligente de estações notebook (Dell Inspiron/Latitude/XPS/Precision, Lenovo ThinkPad/IdeaPad/ThinkBook/Yoga/Legion, HP EliteBook/ProBook/Pavilion/Envy/ZBook, Samsung Galaxy Book, Acer Aspire/Nitro/TravelMate/Swift, ASUS Vivobook/Zenbook/TUF/ROG, Vaio, Dynabook, MacBook, etc.) e exclusão automática de suas telas embutidas (modelo genérico "Desconhecido"/"Generic PNP Monitor" + serial inválido/ausente `0`/`N/A`/`SEM-SN-*`) dos KPIs e listagens. Monitores externos conectados a notebooks continuam contabilizados normalmente.
- ✅ **Toggle opcional** na aba Monitores (`📱 Incluir telas internas de notebooks`) para visualização eventual sem poluir o inventário padrão.
- ✅ **Ficha Técnica da Estação**: Nota discreta em notebooks com apenas tela interna (`"Tela embutida de notebook ignorada do inventário de monitores"`), exibindo normalmente qualquer monitor externo conectado.

### 🖨️ Impressoras & POS (ABA DEDICADA)
- ✅ **Classificação automática**: Impressoras Físicas (USB, Rede/IP, Térmica/ESC-POS) vs Virtuais (Microsoft Print to PDF, XPS, OneNote, Fax, etc.)
- ✅ KPIs contabilizam **apenas impressoras físicas** (virtuais disponíveis via filtro)
- ✅ Sub-aba **Dispositivos POS/PDV**: Extração da seção `Dispositivos POS brutos` dos snapshots v6.5.0
- ✅ Exportação separada para Impressoras e POS

### 🚨 Divergências & Saúde (ABA DEDICADA)
- ✅ **Alerta de Divergência Local × Hostname**: Compara código numérico do `Local` (ex: `14120`) com prefixo do `Nome_Computador` (ex: `14353`)
- ✅ **Semáforo de Saúde do Parque** (baseado no campo `Gerado em:`):
  - 🟢 **Ativo** — Último snapshot ≤ 48 horas
  - 🟡 **Atenção** — Último snapshot > 48h e ≤ 7 dias
  - 🔴 **Offline / Crítico** — Último snapshot > 7 dias ou data inválida
- ✅ Cards de KPI e filtros na sidebar para acompanhar máquinas/lojas que pararam de reportar
- ✅ Gráfico de saúde por unidade e lista detalhada de estações offline com dias sem snapshot

### 📱 Celulares Administrativos (MANTIDO)
- ✅ Leitura direta da planilha **Relatório_Dispositivos** (Google Sheets)
- ✅ Categorização automática de Local via código BPCS
- ✅ Status de comunicação (🟢 OK / 🔴 Desatualizado)

### 📊 Inventário GB / Garantias (MANTIDO)
- ✅ Leitura da planilha **PDV** com mapeamento BPCS → Local (20 lojas)
- ✅ Status de garantia: 🟢 Válida / 🟡 Próxima do Vencimento (90 dias) / 🔴 Vencida

### 🧰 Recursos Gerais
- ✅ Exportação **CSV** (padrão Excel PT-BR: `;` + UTF-8 BOM) e **Excel (.xlsx)** em todas as abas
- ✅ Filtros persistentes entre abas/recarregamentos + botão **🔄 Resetar Filtros**
- ✅ Auditoria de duplicatas em painel expansível na sidebar
- ✅ Cache de 1 hora (protege a cota das APIs do Google) + cache curto de 10 min para processamento
- ✅ Retry automático com backoff exponencial (3 tentativas)
- ✅ Validação de conteúdo baixado do Drive (páginas HTML/erro barradas com aviso visível)
- ✅ Todos os timestamps no Horário de Brasília (UTC-3)
- ✅ Interface **Enterprise Dark** (modo escuro corporativo, sóbrio e rápido)

---

## 🏗️ Arquitetura e Fluxo de Dados

```
┌──────────────────────────┐    ┌───────────────────────────┐
│  GOOGLE DRIVE (público)  │    │  GOOGLE SHEETS (públicas) │
│  Snapshots .txt v6.5.0   │    │  GB (PDV) · Celulares     │
└────────────┬─────────────┘    └─────────────┬─────────────┘
             ▼                                ▼
      drive_client.py                  sheets_client.py
      (API v3 + retry +                (CSV público +
       validação de conteúdo)           fallback de GID)
             └────────────┬───────────────────┘
                          ▼
                      parser.py
             (parsing, deduplicação,
           validações, sanitização,
           ID_Unico, POS, Saúde,
           Divergência Local×Host)
                          ▼
                       app.py
          (Streamlit: KPIs, gráficos,
           tabelas, filtros, exports,
           ficha técnica, actions)
```

---

## 🛠️ Stack Tecnológica

| Categoria | Tecnologia |
|-----------|------------|
| **Linguagem** | Python 3.11+ |
| **Dashboard** | Streamlit |
| **Dados** | Pandas |
| **Gráficos** | Plotly |
| **Exportação Excel** | OpenPyXL |
| **HTTP / Retry** | Requests |
| **Nuvem** | Google Drive API v3 + Google Sheets (CSV público) |
| **Credenciais** | python-dotenv |
| **Fuso Horário** | pytz |

---

## 📋 Pré-requisitos

- Windows 10/11
- Conexão com a internet (acesso ao Google Drive/Sheets)
- Navegador moderno (Chrome, Edge, Firefox)
- Uma **Google Drive API Key** gratuita (guia abaixo)

> **Nota:** o script `instalar.bat` cuida de instalar o Python e todas as dependências automaticamente.

---

## 🚀 Instalação

### Passo 1 — Clone o repositório
```powershell
git clone https://github.com/sunstrix/Dashboard-TI.git
```
*Ou baixe o ZIP e extraia na sua Área de Trabalho.*

### Passo 2 — Instale as dependências
1. Navegue até `Desktop\Dashboard-TI`
2. Clique com o botão direito em **`instalar.bat`** → **"Executar como administrador"**
3. Aguarde a mensagem **"INSTALACAO CONCLUIDA COM SUCESSO!"**

O script verifica o Python, instala dependências, gera `instalar.log` e cria o atalho `executar.bat`.

### Passo 3 — Configure a API Key
1. Copie `.env.example` e renomeie para `.env`
2. Substitua o valor de `GOOGLE_DRIVE_API_KEY` pela sua chave real (guia abaixo)

---

## 🔑 Como Gerar sua Google Drive API Key (Gratuita)

<details>
<summary><b>Clique para ver o passo a passo</b></summary>

O dashboard acessa uma **pasta pública** no Google Drive. Basta uma API Key simples (sem OAuth, sem conta de serviço).

1. Acesse o [Google Cloud Console](https://console.cloud.google.com/)
2. Crie um novo projeto (ou selecione um existente)
3. Menu lateral → **"APIs e Serviços" > "Biblioteca"**
4. Pesquise por **"Google Drive API"** e clique em **"ATIVAR"**
5. Vá em **"APIs e Serviços" > "Credenciais"**
6. Clique em **"+ CRIAR CREDENCIAIS"** → **"Chave de API"**
7. Copie a chave gerada e cole no arquivo `.env`

⚠️ **Não é necessário** configurar a "Tela de permissão OAuth" (acesso apenas leitura em pasta pública).

</details>

---

## ⚙️ Configuração (.env)

| Variável | Obrigatória | Padrão (fallback) | Descrição |
|----------|:-----------:|-------------------|-----------|
| `GOOGLE_DRIVE_API_KEY` | ✅ Sim | — | Chave da API do Google Drive |
| `DRIVE_FOLDER_ID` | ❌ Não | `1EldWrM7…CsX3d` | Pasta pública dos snapshots `.txt` |
| `SHEETS_SPREADSHEET_ID` | ❌ Não | `1Vr4T1x8…KRHiA` | Planilha do Inventário GB |
| `SHEETS_GID_PDV` | ❌ Não | `1312090202` | GID da aba **PDV** |
| `SHEETS_SPREADSHEET_ID_CELULARES` | ❌ Não | `1JBJDDee…ZVct` | Planilha de Celulares Administrativos |
| `SHEETS_GID_CELULARES` | ❌ Não | `0` | GID da aba **Relatório_Dispositivos** |
| `DRIVE_FOLDER_ID_GB_PERIFERICOS` | ❌ Não | `19LF-SGi…DIGJ` | *(TODO)* Snapshots de periféricos GB |

> **Regra de ouro:** todas as variáveis opcionais já funcionam com o padrão definido no `config.py`. Defina-as apenas para apontar o dashboard para outro ambiente (ex: testes) **sem alterar código**.
> No **Streamlit Cloud**, configure em *Settings → Secrets*.

---

## ▶️ Como Executar

**Opção 1 — Duplo clique (recomendado):** execute `executar.bat`.

**Opção 2 — Terminal:**
```powershell
cd Desktop\Dashboard-TI
streamlit run app.py
```
O dashboard abre em `http://localhost:8501`.

---

## 📂 Estrutura do Projeto

```
Dashboard-TI/
│
├── app.py               # Arquivo principal do dashboard (Streamlit)
├── config.py            # Configurações centralizadas (API, cores, regras, 20 lojas)
├── drive_client.py      # Integração com Google Drive API v3 (+ validação de conteúdo)
├── sheets_client.py     # Download das planilhas públicas via CSV (+ fallback de GID)
├── parser.py            # Parsers de snapshots/planilhas + deduplicação + ID_Unico + POS + Saúde + Divergência
├── requirements.txt     # Dependências Python
├── instalar.bat         # Instalação automatizada (Windows)
├── executar.bat         # Atalho para iniciar o dashboard
├── .env                 # Variáveis de ambiente (NÃO versionado)
├── .env.example         # Template de configuração
├── .gitignore           # Arquivos ignorados pelo Git
├── .streamlit/          # Configurações do Streamlit Cloud (tema Enterprise Dark)
├── README.md            # Esta documentação
└── instalar.log         # Log da instalação (gerado automaticamente)
```

---

## 📄 Formato do Snapshot (v6.5.0)

Cada máquina executa o script de coleta (**Setup_CPFANI**) e gera um `.txt` no padrão:

```
============================================================
   SNAPSHOT CP FANI V6.5.0 (Edição Enterprise + POS)
   Gerado em: 14/12/2026 10:59:54
============================================================
[ID]
Local : 25341 – DOM PEDRO
Usuário : Alex
[HARDWARE]
  Nome_Computador     : 25341-ALEX-PDV
  Modelo_Sistema      : A520M-D
  Processador         : AMD Ryzen 5 5600G with Radeon Graphics
  Memoria_RAM         : 31,4 GB
  Windows             : Microsoft Windows 11 Pro
  ID                  : 03000200-0400-0500-0006-000700080009
[SUPORTE]
  RustDesk            : 1499156040
  AnyDesk             : 987654321
  TeamViewer          : 307448847
============================================================
PERIFÉRICOS — MONITORES
============================================================
Monitor 1:
  Modelo      : LG 24MK430
  ID_Unico    : SEM-SN-D09466ACE2D1-M1
  Nº de Série : 105NTMX2A775
...
============================================================
PERIFÉRICOS — IMPRESSORAS
============================================================
Impressora 1:
  Nome        : Bematech MP-4200 TH
  Serial      : 123456789
  Modelo      : MP-4200 TH
  IP          : 192.168.1.50
...
Dispositivos POS brutos
============================================================
Dispositivo POS: SAT Elgin Link - SN: 123456789
Dispositivo POS: PinPad Gertec PPC920 - SN: 987654321
============================================================
```

Arquivos nomeados no padrão: `CPFANI_Hardware_Snapshot_<ID>.txt`

### Novidades v6.5.0 (Setup_CPFANI)
- ✅ Campo **RustDesk** na seção `[SUPORTE]`
- ✅ Campo **ID_Unico** em monitores (identificador primário confiável)
- ✅ Subseção **Dispositivos POS brutos** dentro de IMPRESSORAS DETECTADAS
- ✅ Detecção aprimorada de impressoras de rede/USB/térmicas

---

## 🔁 Regra de Deduplicação

A pasta do Drive acumula múltiplos snapshots da mesma máquina. Regra aplicada:

| Critério | Descrição |
|----------|-----------|
| **Identificador Único** | Campo `ID` da seção `[HARDWARE]` (UUID do hardware) |
| **Critério de Seleção** | Snapshot com a data `Gerado em:` mais recente |
| **Fallback de Data** | Se `Gerado em:` ausente, usa `modifiedTime` do Drive |
| **Data Sentinela** | Sem nenhuma data válida → `01/01/1970` (máquina aparece como 🔴 Offline) |
| **Resultado** | Apenas o snapshot mais recente de cada ID entra no inventário |
| **Auditoria** | Descartes registrados no expander **"📊 Auditoria de Dados"** na sidebar |

⚠️ **Nome_Computador** e **nome do arquivo** NÃO são usados na deduplicação — apenas o Hardware ID é confiável.

---

## ☁️ Fontes de Dados

| Fonte | Conteúdo | Autenticação | Cache |
|-------|----------|--------------|:-----:|
| **Google Drive** | Snapshots `.txt` (computadores, monitores, impressoras, POS) | API Key (leitura pública) | 1h |
| **Google Sheets** | Inventário GB — aba **PDV** | Link público (CSV) | 1h |
| **Google Sheets** | Celulares — aba **Relatório_Dispositivos** | Link público (CSV) | 1h |

---

## 🎨 Identidade Visual Enterprise Dark

Tema **corporativo moderno, sóbrio e rápido** (alinhado ao **Setup_CPFANI**):

| Elemento | Cor | Uso |
|----------|-----|-----|
| **Fundo Principal** | `#0F1115` | Grafite profundo - background do app |
| **Containers / Cards / Sidebar** | `#161920` | Com bordas finas `1px` `#252A34`, `border-radius: 6px` |
| **Inputs / Superfícies Internas** | `#1C2029` | Campos de texto, selects, tabelas |
| **Primária (Destaque)** | `#2563EB` | Azul corporativo - botões, links, títulos, KPIs |
| **🟢 Ativo / OK** | `#10B981` | Semáforo verde - saúde ativa, sucesso |
| **🟡 Atenção / Divergência** | `#F59E0B` | Semáforo amarelo - atenção, divergência local |
| **🔴 Offline / Crítico** | `#EF4444` | Semáforo vermelho - offline, erro, crítico |
| **Texto Principal** | `#E8EAED` | Branco suave para leitura |
| **Texto Secundário** | `#8E96A3` | Cinza para labels, placeholders |
| **Fonte** | `Segoe UI, Roboto, Inter, sans-serif` | Sistema tipográfico corporativo |

### Estrutura do Painel
- **Sidebar compacta**: Filtros essenciais (Unidade, Semáforo, Divergência, SO, Busca Global) + Botão Atualização
- **KPIs superiores**: 6 cards alinhados com contadores críticos
- **Abas bem organizadas**: `Visão Geral & Estações` · `Monitores` · `Impressoras & POS` · `Divergências & Saúde`
- **Ficha Técnica da Estação**: Painel dedicado ao selecionar qualquer máquina, com hardware completo, botões RustDesk/AnyDesk, monitores (ID_Unico), impressoras, POS, rede

---

## 🔄 Atualização dos Dados

- Atualização automática a cada **1 hora** (cache do Streamlit)
- Atualização imediata: botão **"🔄 Atualizar Dados (Drive + Sheets)"** na sidebar, ou reinicie o app
- Processamento pesado em cache de **10 minutos** (evita reprocessar a cada clique)

---

## 🔒 Segurança

- ✅ `.env` e `env` no `.gitignore` — credenciais nunca são versionadas
- ✅ API Key simples (leitura pública, sem OAuth)
- ✅ IDs de infraestrutura configuráveis por variável de ambiente (fallback no `config.py`)
- ✅ Cache de 1 hora para otimizar a cota da API
- ✅ Buscas com `re.escape()` (sem regex injection)
- ✅ Sanitização de caracteres ilegais do openpyxl (exportação Excel segura)
- ✅ Retry automático com backoff exponencial
- ✅ Mensagens claras de erro (403 cota, 404 pasta, conteúdo inválido)
- ✅ Validação de conteúdo HTML/erro do Drive antes do parsing (sem falha silenciosa)

---

## 🧭 Changelog

### v3.2.0 — Dezembro 2026 *(Restauração da Aba Computadores Boticário)*
- 💻 **Aba "Computadores Boticário" restaurada**: Inventário clássico de computadores com KPIs, filtros, gráficos e tabela completa — recuperada do histórico Git (versão pré-rebranding commit 5ddc103)
- 📊 **KPIs clássicos**: Total de Computadores, RAM < 8GB (Alerta), Processadores AMD/Intel, Snapshot + Antigo — com badges coloridos
- 🔍 **Filtros dedicados**: Unidade/Loja, Usuário, Sistema Operacional, Processador (busca parcial), Busca Global (Hostname, Serial, RustDesk, AnyDesk, TeamViewer)
- 📈 **Gráficos Plotly clássicos**: Barras por Unidade, Top 10 Processadores (horizontal), Pizza Distribuição Windows — adaptados ao tema Enterprise Dark
- 📋 **Tabela completa estilo legado**: Status (🟢 OK / 🔴 Desatualizado), Local, Usuário, Hostname, Modelo, Processador, Memória RAM, Status RAM (✅ OK / ⚠️ Baixa / 🔴 Erro Parsing), Windows, Hardware ID, RustDesk, AnyDesk, TeamViewer, Último Snapshot
- 📥 **Exportação CSV/Excel** com dados filtrados
- 🎨 **Alinhamento visual Enterprise Dark**: Cards `#161920`, bordas `#252A34`, destaque `#2563EB`, tipografia Segoe UI
- ♻️ **100% compatível com melhorias atuais**: Priorização RustDesk/AnyDesk, Semáforo de Saúde, Filtro de telas internas de notebooks, ID_Unico, Impressoras Físicas/Virtuais, POS

### v3.1.0 — Dezembro 2026 *(Filtro Automático de Telas Internas de Notebooks)*
- 📱 **Detecção automática de notebooks**: Identificação via `Modelo_Sistema` contra lista configurável de 50+ famílias corporativas (Dell, Lenovo, HP, Samsung, Acer, ASUS, Vaio, Dynabook, Apple, etc.)
- 🖥️ **Exclusão de telas embutidas**: Monitores com modelo genérico (`Desconhecido`, `Generic PNP Monitor`, `Internal`, `LCD`, etc.) + serial inválido/ausente (`0`, `N/A`, `SEM-SN-*`) são marcados como `is_monitor_interno_notebook=True` e excluídos dos KPIs e listagens por padrão
- ✅ **Preservação de monitores externos**: Notebooks com monitor externo real (Samsung, LG, Dell, AOC, Philips, HP com modelo identificável e/ou serial válido) continuam contabilizados normalmente
- 🔘 **Toggle na aba Monitores**: Checkbox `📱 Incluir telas internas de notebooks` (desmarcado por padrão) para visualização eventual
- 📄 **Ficha Técnica inteligente**: Nota discreta em notebooks só com tela interna (`"Tela embutida de notebook ignorada do inventário de monitores"`), monitores externos exibidos normalmente
- ⚙️ **Configurável via `config.py`**: Constantes `NOTEBOOK_MODEL_KEYWORDS`, `INTERNAL_DISPLAY_MODELS`, `INTERNAL_DISPLAY_SERIAL_PREFIXES` para ajustar detecção sem alterar código

### v3.0.0 — Dezembro 2026 *(Rebranding Enterprise + Setup_CPFANI v6.5.0)*
- 🎨 **Rebranding visual completo**: Tema Enterprise Dark (`#0F1115`, `#161920`, `#2563EB`, semáforos `#10B981`/`#F59E0B`/`#EF4444`)
- 🖥️ **Nova estrutura de abas**: Visão Geral & Estações, Monitores, Impressoras & POS, Divergências & Saúde
- 🔗 **Suporte Remoto Prioritário**: RustDesk e AnyDesk em destaque na tabela + botões `rustdesk://` / `anydesk:` + cópia 1-clique na ficha técnica
- 🏪 **20 Lojas CP Fani** no mapeamento BPCS, incluindo nova **"25341 – Dom Pedro"**
- ⚠️ **Alerta Divergência Local × Hostname**: Detecção automática de máquinas remanejadas sem renomear
- 🖥️ **Monitores com ID_Unico**: Identificador primário confiável (ex: `SEM-SN-D09466ACE2D1-M1`) evitando falsos duplicados
- 🖨️ **Impressoras Físicas vs Virtuais**: Classificação automática, KPIs só com físicas, filtro para virtuais
- 🏪 **Dispositivos POS/PDV**: Extração da subseção `Dispositivos POS brutos` dos snapshots v6.5.0
- 🚦 **Semáforo de Saúde do Parque**: Ativo (≤48h) · Atenção (48h-7d) · Offline (>7d/inválido) com KPIs e filtros
- 📄 **Ficha Técnica Interativa**: Hardware, ações rápidas, monitores, impressoras, POS, rede
- 🧹 **Limpeza do repo**: Removido `env` duplicado, `.gitignore` atualizado, README v3.0

### v2.0.0 — Agosto 2026 *(Fase 2)*
- 🐛 Corrigido `TypeError` tz-naive vs tz-aware em Celulares (compatível com pandas 3.x)
- 📱 Fallback para a coluna **"Dias sem comunicação"** (novo formato do relatório, sem coluna de data)
- 📊 Corrigida coluna duplicada "Tipo" na tabela/exportação do Inventário GB
- 🛡️ Downloads do Drive validados: páginas HTML/erro barradas com aviso visível
- ⚙️ IDs de infraestrutura via variáveis de ambiente (zero quebra, com fallback)
- 🔄 Botões renomeados para **"🔄 Resetar Filtros"** (UX mais clara)

### v1.1.0 — Julho 2026 *(Fase 1)*
- 🧠 Persistência de filtros entre abas e recarregamentos (`session_state`)
- 🔎 `re.escape()` em todas as buscas; `.copy()` contra `SettingWithCopyWarning`
- 🔴 RAM com erro de parsing exibida como **"🔴 Erro Parsing"** (antes aparecia como OK)
- ️ Seriais inválidos de periféricos barrados case-insensitive

### v1.0.0 — Junho 2026
- 🎉 Lançamento: inventário administrativo, deduplicação, gráficos, exportações e tema premium

---

## ❓ Troubleshooting

### "Google Drive API Key não configurada"
**Causa:** `.env` inexistente ou vazio.
**Solução:** copie `.env.example` → `.env` e insira sua chave (guia acima).

### "Erro 403: Cota da API excedida"
**Causa:** cota diária gratuita atingida.
**Solução:** aguarde algumas horas ou gere outra API Key. O cache de 1h minimiza o problema.

### "Erro 404: Pasta não encontrada"
**Causa:** `DRIVE_FOLDER_ID` incorreto ou pasta removida.
**Solução:** confira a variável no `.env`/`config.py` e o compartilhamento público da pasta.

### "⚠️ GID '0' da planilha Celulares não encontrado"
**Causa:** o GID configurado não existe na planilha; o sistema exporta a **primeira aba** como fallback automático.
**Solução (opcional):** defina `SHEETS_GID_CELULARES` no `.env`/Secrets com o GID correto da aba (número após `#gid=` na URL).

### "⚠️ Não foi possível baixar o arquivo X (página HTML)"
**Causa:** o Google Drive retornou uma página de aviso (ex: verificação de vírus) em vez do `.txt`.
**Solução:** verifique o compartilhamento/tamanho do arquivo na pasta. Ele é pulado com aviso visível **sem derrubar o painel**.

### "Nenhum arquivo de snapshot encontrado"
**Causa:** pasta do Drive vazia ou sem `.txt`.
**Solução:** execute o script de coleta (**Setup_CPFANI v6.5.0+**) em ao menos uma máquina e confirme o upload.

### "TypeError: Cannot subtract tz-naive and tz-aware…"
**Causa:** versão anterior à v2.0.0.
**Solução:** atualize o repositório (`git pull`) — corrigido na v2.0.0.

### "Python não encontrado" / "Dependências não instaladas"
**Solução:** execute `instalar.bat` como administrador e reinicie o PC; ou `pip install -r requirements.txt`.

### "Porta 8501 em uso"
**Solução:** `streamlit run app.py --server.port 8502`

### "RustDesk/AnyDesk não abrem ao clicar"
**Causa:** Protocolo não associado no Windows.
**Solução:** Instale os clientes RustDesk e AnyDesk. O Windows associará automaticamente `rustdesk://` e `anydesk:`.

---

## 🤝 Contribuições

1. Faça um fork do projeto
2. Crie uma branch (`git checkout -b feature/NovaFeature`)
3. Commit (`git commit -m 'Adiciona NovaFeature'`)
4. Push (`git push origin feature/NovaFeature`)
5. Abra um Pull Request

---

## 📞 Contato

Projeto proprietário e confidencial. Todos os direitos reservados à **CP Fani**.

- **Desenvolvedor:** Alex Paulo
- **Projeto:** Dashboard de Inventário de TI — CP Fani
- **Versão:** 3.2.0
- **Compatibilidade:** Snapshots Setup_CPFANI v6.5.0+
- **Última Atualização:** Dezembro 2026

---

**Desenvolvido com ❤️ para otimizar a gestão de infraestrutura de TI da CP Fani**