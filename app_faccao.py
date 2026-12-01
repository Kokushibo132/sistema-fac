import streamlit as st
import sqlite3
import pandas as pd
import requests
import random
from datetime import datetime

# ==========================================================
# ⚙️ CONFIGURAÇÕES DA FACÇÃO NEMESIS (100% PREENCHIDO)
# ==========================================================
NOME_FACCAO = "NEMESIS — PAINEL OFICIAL"

# --- CATÁLOGO OFICIAL POR CATEGORIAS ---
CATALOGO = {
    "🧨 Munições": {
        "Munição de Pistola": {"com_parceria": 500, "sem_parceria": 550},
        "Munição de SMG": {"com_parceria": 600, "sem_parceria": 650}
    },
    "💊 Drogas / Pacotes": {
        "Pacote de Meth": {"com_parceria": 1000, "sem_parceria": 1125}
    }
}

# --- TODOS OS 17 WEBHOOKS DO DISCORD ---
WEBHOOK_REGISTRO = "https://discord.com/api/webhooks/1577351897143054386/8PQyV7n-rfZluDIlPm3tu8GRe7WZfA15w6tKOwog1XagC9e0W3Ol-p4gtUZ8ukIZYCv6"
WEBHOOK_APROVAR_REGISTRO = "https://discord.com/api/webhooks/1577352362316796087/_OBMvvMvTnlzepjLpe4cjqHwPisZmw9T6Wz_ngaRewWWG-JpYgaNrvOKghgFiz1hwxOU"
WEBHOOK_HIERARQUIA = "https://discord.com/api/webhooks/1577352784574025810/yDYobUgvJZtjRX0unBHJbp1E9sYdPo7fUoasDCrxUtyyQVbbHqB_BgGEq7oD1ZNa_T_C"
WEBHOOK_BEM_VINDO = "https://discord.com/api/webhooks/1577352897841201355/KVVgnSGLRsaF2m_PErDVoh0uncEEv0xAY1KCU3PVBhyYGc1H09kpJIfylQR7LuyrnMrn"
WEBHOOK_CALCULAR_VENDA = "https://discord.com/api/webhooks/1577353003848048751/feuMoa_J7X-gDKMTvpTqB9FCVgQwWtOx2ZJwfODIdgxOmBazrsRDBItnbGh8hLPWsMPd"
WEBHOOK_AVISOS = "https://discord.com/api/webhooks/1577353162141081822/sTuWMIX121nnRwSW8JV_8qgRDki_jLl2J4GijZAbKT5eVXi1SYeyf4KUpuuUn1mha5b6"
WEBHOOK_REGRAS = "https://discord.com/api/webhooks/1577353243430879252/eyhehzKjWzruCd2U1JD-0_RnX1JpJcdhwaNzLe2Bb1jlTCP0_nGkSaGVFFG52waxhbEj"
WEBHOOK_RANK_RECRUTADORES = "https://discord.com/api/webhooks/1577353323747610695/aCVnHZ3HU3O82lCWYFtqoyHjKfsxo-6-WRNAA8oDNZivIv872laSo3BcdQcn6a1cxq80"
WEBHOOK_RANK_FARMADORES = "https://discord.com/api/webhooks/1577353389308641393/6vxmUdKDlvEi7bhJMJXNszZQIKNL4Eg0RXEfaIvJznztKOPc8KT7walMD-QZqB78Vbn3"
WEBHOOK_AUSENCIA = "https://discord.com/api/webhooks/1577353485635162176/fI6Fbkwe0ONvQ_k6J5zIfsGEG9pNBYjPBgQC65qTjDYc6z0worJ0ef82Al0EAjsWXnec"
WEBHOOK_SORTEIOS = "https://discord.com/api/webhooks/1577353723229901024/YbrdjEABbP6CoBybgUaWMUbFLtrUsVnuPVKzUeTEOApTwteJiHOJRd80dHuQfrUTivXx"
WEBHOOK_ADVERTENCIAS = "https://discord.com/api/webhooks/1577353793589219409/hwSSSjZJQnYeT40ND0y2FPxGFiq7hp484Ko2oSTPw8km8rWYBGtWB28rdKUll_jKuoJT"
WEBHOOK_REGISTRAR_ENCOMENDAS = "https://discord.com/api/webhooks/1577354298919096411/viC3cqenbnzLbCKdlGGe6Cr8C3VTT4OeI46ZOuxx5mb535mdDDg5GQGo2gZomUJV2gnJ"
WEBHOOK_REGISTRAR_VENDAS = "https://discord.com/api/webhooks/1577354401218170932/6I3QrMeeZUVfsSIsAqbtWUD51x_d5Ey8tVIwjpEshTjqhEC47BLECzIrwINrBlz2QuC-"
WEBHOOK_ENTREGAR_ENCOMENDAS = "https://discord.com/api/webhooks/1577354480540717086/LuPYiX1UCGGxWr7z9Nan1Kei1oeipUc6lLgIuRCKSIV4zcmakXF6VtzTVG8t3tPAYqaH"
WEBHOOK_ENVIAR_FARM = "https://discord.com/api/webhooks/1577354784267046982/vQQe4HMwUvCYBFTpiEooesAO8m27OGXxEqjlyr6-D3jqVDxXCTFJUvcjW9Xsb5bjwzo3"
WEBHOOK_ENVIAR_AVISOS = "https://discord.com/api/webhooks/1577355053486833758/_Hmzft32cjHGmC-ADCOBqZveePKcmiVKrRCQ61mzzSw5vzlYaHBDA50CrCGYJH3cEz6t"

# --- TODOS OS CARGOS DA HIERARQUIA NEMESIS ---
CARGOS_NEMESIS = [
    "👑 Líder 00",
    "🔱 Líder 01",
    "🔱 Líder 02",
    "🔱 Líder 03",
    "💎 Gerente Geral",
    "💰 Gerente Vendas",
    "🧑‍🌾 Gerente Farm",
    "📋 Recrutador",
    "☠️ Líder Elite",
    "☠️ Gerente Elite",
    "☠️ Elite",
    "⚜️ Membro",
    "❌ Sem Registro"
]

# --- REGRAS OFICIAIS NEMESIS ---
REGRAS_TEXTO = """# NEMESIS — REGRAS DA FACÇÃO

**1. Respeito**
- Respeitar todos os membros e a hierarquia.
- Proibido causar intrigas ou brigas internas.
- Não vazar informações da facção.

**2. Hierarquia**
- Respeitar as ordens da liderança.
- Não utilizar o cargo para benefício próprio.
- Decisões importantes devem ser alinhadas com a gestão.

**3. Ações**
- Manter comunicação pelo rádio.
- Seguir as orientações dos responsáveis.
- Respeitar as regras da cidade.
- Proibido abandonar ações sem justificativa.

**4. Atividade**
- Manter presença e participação na facção.
- Avisar a liderança em caso de ausência.
- Comparecer às reuniões convocadas.

**5. Materiais**
- Proibido retirar ou vender materiais sem autorização.
- Não repassar informações ou recursos a terceiros.

**6. Punições**
- Advertência (ADV).
- Perda de cargo.
- Desligamento da facção (PD).

**O descumprimento das regras poderá resultar em punições, conforme a gravidade da situação.**

**NEMESIS — LEALDADE, RESPEITO E DISCIPLINA.**"""
# ==========================================================

def enviar_discord(webhook_url, titulo, descricao, cor=3447003, mencionar_todos=False):
    if not webhook_url or not webhook_url.startswith("http"):
        return
    payload = {
        "content": "@everyone" if mencionar_todos else "",
        "embeds": [{
            "title": titulo,
            "description": descricao,
            "color": cor,
            "footer": {"text": f"{NOME_FACCAO} • {datetime.now().strftime('%d/%m/%Y %H:%M')}"}
        }]
    }
    try:
        requests.post(webhook_url, json=payload)
    except Exception:
        pass

# --- BANCO DE DADOS LOCAL ---
conn = sqlite3.connect("nemesis_db.sqlite", check_same_thread=False)
c = conn.cursor()
c.execute("CREATE TABLE IF NOT EXISTS membros (id INTEGER PRIMARY KEY AUTOINCREMENT, nome_rp TEXT, passaporte TEXT, discord_user TEXT, recrutador TEXT, cargo TEXT, status TEXT)")
c.execute("CREATE TABLE IF NOT EXISTS farm (id INTEGER PRIMARY KEY AUTOINCREMENT, membro TEXT, item TEXT, quantidade INTEGER, link_print TEXT, data TEXT)")
c.execute("CREATE TABLE IF NOT EXISTS vendas (id INTEGER PRIMARY KEY AUTOINCREMENT, vendedor TEXT, comprador TEXT, produto TEXT, qtd INTEGER, parceria TEXT, total REAL, data TEXT)")
c.execute("CREATE TABLE IF NOT EXISTS encomendas (id INTEGER PRIMARY KEY AUTOINCREMENT, cliente TEXT, produto TEXT, qtd INTEGER, parceria TEXT, total REAL, prazo TEXT, status TEXT)")
c.execute("CREATE TABLE IF NOT EXISTS ausencias (id INTEGER PRIMARY KEY AUTOINCREMENT, membro TEXT, motivo TEXT, retorno TEXT)")
c.execute("CREATE TABLE IF NOT EXISTS elite (id INTEGER PRIMARY KEY AUTOINCREMENT, candidato TEXT, horarios TEXT, experiencia TEXT)")
c.execute("CREATE TABLE IF NOT EXISTS advertencias (membro TEXT PRIMARY KEY, qtd INTEGER, ultimo_motivo TEXT)")
c.execute("CREATE TABLE IF NOT EXISTS uniforme (id INTEGER PRIMARY KEY, descricao TEXT, imagem_url TEXT)")
conn.commit()

def atualizar_ranking_discord(tipo):
    if tipo == "farm":
        dados = c.execute("SELECT membro, COUNT(*) as metas, SUM(quantidade) as total FROM farm GROUP BY membro ORDER BY metas DESC LIMIT 10").fetchall()
        if dados:
            texto = "\n".join([f"**{i+1}º** {m} — `{metas}` metas (`{tot}` itens)" for i, (m, metas, tot) in enumerate(dados)])
            enviar_discord(WEBHOOK_RANK_FARMADORES, "🏆 RANKING ATUALIZADO — FARMADORES NEMESIS", texto, 3066993)
    elif tipo == "recrut":
        dados = c.execute("SELECT recrutador, COUNT(*) as qtd FROM membros WHERE status='Aprovado' AND recrutador != '' GROUP BY recrutador ORDER BY qtd DESC LIMIT 10").fetchall()
        if dados:
            texto = "\n".join([f"**{i+1}º** {rec} — `{qtd}` recrutados" for i, (rec, qtd) in enumerate(dados)])
            enviar_discord(WEBHOOK_RANK_RECRUTADORES, "🎖️ RANKING ATUALIZADO — RECRUTADORES NEMESIS", texto, 15844367)

def publicar_hierarquia_discord():
    linhas = []
    for cargo in CARGOS_NEMESIS:
        membros_cargo = c.execute("SELECT passaporte, nome_rp FROM membros WHERE status='Aprovado' AND cargo=?", (cargo,)).fetchall()
        if membros_cargo:
            nomes = ", ".join([f"[{p}] {n}" for p, n in membros_cargo])
            linhas.append(f"**{cargo}**\n{nomes}\n")
        else:
            linhas.append(f"**{cargo}**\n*Vago*\n")
    enviar_discord(WEBHOOK_HIERARQUIA, "👑 HIERARQUIA OFICIAL — NEMESIS", "\n".join(linhas), 15844367)

st.set_page_config(page_title=NOME_FACCAO, page_icon="🔱", layout="wide")

# --- MENU LATERAL ABERTO PARA TODOS ---
st.sidebar.title("🔱 NEMESIS")
st.sidebar.caption("Lealdade, Respeito e Disciplina")

menus = [
    "📋 Registro / Setagem",
    "🌾 Meta de Farm & Rank",
    "💰 Calculadora & Registro de Vendas",
    "📦 Encomendas & Entregas",
    "✈️ Registrar Ausência",
    "💀 Teste Tropa de Elite",
    "👑 Hierarquia, Regras & Uniforme",
    "⚙️ Painel da Liderança (Aprovar, Cargos, ADV, Avisos, Sorteio)"
]
escolha = st.sidebar.radio("Navegação", menus)

# ==========================================================
# 1. REGISTRO / SETAGEM
# ==========================================================
if escolha == "📋 Registro / Setagem":
    st.header("📋 Solicitação de Registro — NEMESIS")
    with st.form("form_registro"):
        nome_rp = st.text_input("Nome Completo no RP")
        passaporte = st.text_input("Passaporte (ID)")
        discord_user = st.text_input("Seu @ do Discord")
        recrutador = st.text_input("Quem recrutou você? (Nome/ID)")
        if st.form_submit_button("Enviar Registro"):
            if not nome_rp or not passaporte:
                st.error("Preencha Nome e Passaporte.")
            else:
                c.execute("INSERT INTO membros (nome_rp, passaporte, discord_user, recrutador, cargo, status) VALUES (?, ?, ?, ?, '❌ Sem Registro', 'Pendente')",
                          (nome_rp, passaporte, discord_user, recrutador))
                conn.commit()
                msg_reg = f"**Nome:** [{passaporte}] {nome_rp}\n**Discord:** {discord_user}\n**Recrutador:** {recrutador or 'Não informado'}\n**Status:** Aguardando Aprovação (❌ Sem Registro)"
                enviar_discord(WEBHOOK_REGISTRO, "📋 Novo Pedido de Registro — NEMESIS", msg_reg, 15844367)
