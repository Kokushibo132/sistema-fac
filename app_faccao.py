import streamlit as st
import sqlite3
import pandas as pd
import requests
import random
from datetime import datetime

# ==========================================================
# ⚙️ CONFIGURAÇÕES DA FACÇÃO NEMESIS (VERSÃO DEFINITIVA)
# ==========================================================
NOME_FACCAO = "NEMESIS — PAINEL OFICIAL"

# --- CATÁLOGO OFICIAL POR CATEGORIAS ---
CATALOGO = {
    "Munições": {
        "Munição de Pistola": {"com_parceria": 500, "sem_parceria": 550},
        "Munição de SMG": {"com_parceria": 600, "sem_parceria": 650}
    },
    "Drogas / Pacotes": {
        "Pacote de Meth": {"com_parceria": 1000, "sem_parceria": 1125}
    }
}

# --- TODOS OS 17 WEBHOOKS DO DISCORD ---
WEBHOOK_REGISTRO = "https://discord.com"
WEBHOOK_APROVAR_REGISTRO = "https://discord.com"
WEBHOOK_HIERARQUIA = "https://discord.com"
WEBHOOK_BEM_VINDO = "https://discord.com"
WEBHOOK_CALCULAR_VENDA = "https://discord.com"
WEBHOOK_AVISOS = "https://discord.com"
WEBHOOK_REGRAS = "https://discord.com"
WEBHOOK_RANK_RECRUTADORES = "https://discord.com"
WEBHOOK_RANK_FARMADORES = "https://discord.com"
WEBHOOK_AUSENCIA = "https://discord.com"
WEBHOOK_SORTEIOS = "https://discord.com"
WEBHOOK_ADVERTENCIAS = "https://discord.com"
WEBHOOK_REGISTRAR_ENCOMENDAS = "https://discord.com"
WEBHOOK_REGISTRAR_VENDAS = "https://discord.com"
WEBHOOK_ENTREGAR_ENCOMENDAS = "https://discord.com"
WEBHOOK_ENVIAR_FARM = "https://discord.com"
WEBHOOK_ENVIAR_AVISOS = "https://discord.com"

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
REGRAS_TEXTO = """### NEMESIS — REGRAS DA FACÇÃO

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

# --- MENU LATERAL SEM EMOJIS QUE TRAVAM ---
st.sidebar.title("🔱 NEMESIS")
st.sidebar.caption("Lealdade, Respeito e Disciplina")

escolha = st.sidebar.radio(
    "Navegação",
    [
        "1. Registro / Setagem",
        "2. Meta de Farm & Rank",
        "3. Calculadora & Vendas",
        "4. Encomendas & Entregas",
        "5. Registrar Ausência",
        "6. Teste Tropa de Elite",
        "7. Hierarquia, Regras & Uniforme",
        "8. Painel da Liderança"
    ]
)

# ==========================================================
# 1. REGISTRO / SETAGEM
# ==========================================================
if escolha.startswith("1."):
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
                enviar_discord(WEBHOOK_APROVAR_REGISTRO, "⏳ Ficha Pendente para Aprovação", msg_reg, 15105570)
