# frontend/pages/movimentacao.py
import sys
import os
import pandas as pd
import streamlit as st
import plotly.express as px

caminho_raiz = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
if caminho_raiz not in sys.path:
    sys.path.append(caminho_raiz)

from utils.produtos_utils import carregar_produtos
from utils.saidas_utils import carregar_saidas
from utils.entradas_utils import carregar_entradas
from utils.nichos_utils import obter_termo_estoque

st.set_page_config(layout="wide", initial_sidebar_state="collapsed")
st.markdown('<style>[data-testid="collapsedControl"] {display: none;} [data-testid="stSidebar"] {display: none;}</style>', unsafe_allow_html=True)

if "usuario_logado" not in st.session_state or st.session_state["usuario_logado"] is None:
    st.error("Acesso restrito. Efetue o login para continuar.")
    st.stop()

nicho_atual = st.session_state.get("nicho")
if not nicho_atual:
    st.warning("Selecione uma área de atuação na página inicial.")
    st.stop()

termo_estoque = obter_termo_estoque(nicho_atual)
st.title(f"🔄 Controle de {termo_estoque} - {nicho_atual}")

if st.button("⬅️ Retornar ao Menu Principal"):
    st.switch_page("app.py")

df_produtos = carregar_produtos(nicho_atual)
if not df_produtos.empty:
    df_produtos.columns = [c.strip().title() for c in df_produtos.columns]

df_saidas = carregar_saidas(nicho_atual)
if not df_saidas.empty:
    df_saidas.columns = [c.strip().title() for c in df_saidas.columns]

df_entradas = carregar_entradas(nicho_atual)

dfs = []

if not df_entradas.empty:
    df_ent = df_entradas[['Data', 'Produto', 'Quantidade']].copy()
    df_ent['Tipo'] = 'Entrada 🟢'
    dfs.append(df_ent)
    
if not df_saidas.empty and 'Data' in df_saidas.columns:
    df_sai = df_saidas[['Data', 'Produto', 'Quantidade']].copy()
    df_sai['Tipo'] = 'Saída 🔴'
    dfs.append(df_sai)

if len(dfs) > 0:
    df_hist = pd.concat(dfs, ignore_index=True)
    df_hist['Data'] = pd.to_datetime(df_hist['Data'], errors='coerce')
    df_hist = df_hist.dropna(subset=['Data'])
    
    if not df_produtos.empty and 'Categoria' in df_produtos.columns:
        df_cat = df_produtos[['Nome', 'Categoria']].rename(columns={'Nome': 'Produto'})
        df_hist = pd.merge(df_hist, df_cat, on='Produto', how='left')
    
    if 'Categoria' not in df_hist.columns:
        df_hist['Categoria'] = 'Não Informada'
    df_hist['Categoria'] = df_hist['Categoria'].fillna('Não Informada')

    if not df_hist.empty:
        df_hist['Sub_Data'] = df_hist['Data'].dt.date
        df_hist['Ano'] = df_hist['Data'].dt.year.astype(str)
        df_hist['Mês'] = df_hist['Data'].dt.month.map({
            1: '01 - Jan', 2: '02 - Fev', 3: '03 - Mar', 4: '04 - Abr', 
            5: '05 - Mai', 6: '06 - Jun', 7: '07 - Jul', 8: '08 - Ago', 
            9: '09 - Set', 10: '10 - Out', 11: '11 - Nov', 12: '12 - Dez'
        })
        df_hist['Quantidade'] = pd.to_numeric(df_hist['Quantidade'], errors='coerce').fillna(0).astype(int)
    else:
        df_hist = pd.DataFrame(columns=['Data', 'Produto', 'Quantidade', 'Tipo', 'Ano', 'Mês', 'Categoria'])
else:
    df_hist = pd.DataFrame(columns=['Data', 'Produto', 'Quantidade', 'Tipo', 'Ano', 'Mês', 'Categoria'])

st.markdown("### 🔎 Análise de Período")
col1, col2, col3 = st.columns(3)
with col1:
    anos = ['Todos'] + sorted(df_hist['Ano'].unique().tolist()) if not df_hist.empty else ['Todos']
    ano_sel = st.selectbox("📅 Período Anual", anos)
with col2:
    meses = ['Todos'] + sorted(df_hist['Mês'].dropna().unique().tolist()) if not df_hist.empty else ['Todos']
    mes_sel = st.selectbox("📆 Período Mensal", meses)
with col3:
    cats = ['Todos'] + sorted(df_hist['Categoria'].unique().tolist()) if not df_hist.empty else ['Todos']
    cat_sel = st.selectbox("🗂️ Filtrar por Categoria", cats)

df_filtrado = df_hist.copy()
if not df_filtrado.empty:
    if ano_sel != 'Todos': df_filtrado = df_filtrado[df_filtrado['Ano'] == ano_sel]
    if mes_sel != 'Todos': df_filtrado = df_filtrado[df_filtrado['Mês'] == mes_sel]
    if cat_sel != 'Todos': df_filtrado = df_filtrado[df_filtrado['Categoria'] == cat_sel]

st.write("")
col_m1, col_m2, col_m3 = st.columns(3)
total_ent = df_filtrado[df_filtrado['Tipo'] == 'Entrada 🟢']['Quantidade'].sum() if not df_filtrado.empty else 0
total_sai = df_filtrado[df_filtrado['Tipo'] == 'Saída 🔴']['Quantidade'].sum() if not df_filtrado.empty else 0

with col_m1: st.metric("📦 Entradas Efetuadas", f"{total_ent} un")
with col_m2: st.metric("📤 Saídas Efetuadas", f"{total_sai} un")
with col_m3: st.metric("🔄 Movimentação Líquida", f"{total_ent - total_sai} un")

st.divider()

if df_filtrado.empty:
    st.info("Os dados selecionados não constam nos registros.")
else:
    if not df_produtos.empty:
        df_prod_base = df_produtos[['Nome']].copy().rename(columns={'Nome': 'Produto'})
        df_saidas_filt = df_filtrado[df_filtrado['Tipo'] == 'Saída 🔴'].groupby('Produto')['Quantidade'].sum().reset_index()
        df_mov = pd.merge(df_prod_base, df_saidas)