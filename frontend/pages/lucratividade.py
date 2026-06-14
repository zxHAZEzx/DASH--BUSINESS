# frontend/pages/lucratividade.py
import sys
import os
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

caminho_raiz = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
if caminho_raiz not in sys.path:
    sys.path.append(caminho_raiz)

from utils.saidas_utils import carregar_saidas
from utils.produtos_utils import carregar_produtos

st.set_page_config(layout="wide", page_title="Análise de Desempenho")

if "nicho" not in st.session_state:
    st.warning("Selecione uma área de atuação na página inicial.")
    st.stop()

nicho_atual = st.session_state["nicho"]

st.markdown("""
    <style>
    .block-container { padding-top: 2rem; padding-bottom: 0rem; }
    </style>
""", unsafe_allow_html=True)

st.title(f"📊 Painel de Desempenho Financeiro - {nicho_atual}")

if st.button("⬅️ Retornar ao Menu Principal"):
    st.switch_page("app.py")

df_saidas = carregar_saidas(nicho_atual)
df_produtos = carregar_produtos(nicho_atual)

if len(df_saidas) == 0:
    st.info("Amostragem de dados insuficiente para compor o painel.")
    st.stop()

if not df_produtos.empty:
    df_cat = df_produtos[['Nome', 'Categoria']].rename(columns={'Nome': 'Produto'})
    df_saidas = pd.merge(df_saidas, df_cat, on='Produto', how='left')
if 'Categoria' not in df_saidas.columns:
    df_saidas['Categoria'] = 'Não Informada'
df_saidas['Categoria'] = df_saidas['Categoria'].fillna('Não Informada')

df_saidas['Data'] = pd.to_datetime(df_saidas['Data'])
df_saidas['Zero_Data'] = df_saidas['Data'].dt.date
df_saidas['Ano'] = df_saidas['Data'].dt.year.astype(str)
meses_map = {1: '01 - Jan', 2: '02 - Fev', 3: '03 - Mar', 4: '04 - Abr', 5: '05 - Mai', 6: '06 - Jun', 
             7: '07 - Jul', 8: '08 - Ago', 9: '09 - Set', 10: '10 - Out', 11: '11 - Nov', 12: '12 - Dez'}
df_saidas['Mês'] = df_saidas['Data'].dt.month.map(meses_map)

st.markdown("### 🔎 Critérios de Avaliação")
col_f1, col_f2, col_f3, col_f4 = st.columns(4)

with col_f1:
    anos_disponiveis = ['Todos'] + sorted(df_saidas['Ano'].unique().tolist())
    ano_selecionado = st.selectbox("📅 Período Anual", anos_disponiveis)

with col_f2:
    meses_disponiveis = ['Todos'] + sorted(df_saidas['Mês'].unique().tolist())
    mes_selecionado = st.selectbox("📆 Período Mensal", meses_disponiveis)

with col_f3:
    categorias_disponiveis = ['Todos'] + sorted(df_saidas['Categoria'].unique().tolist())
    categoria_selecionada = st.selectbox("🗂️ Categoria", categorias_disponiveis)

with col_f4:
    produtos_disponiveis = ['Todos'] + sorted(df_saidas['Produto'].unique().tolist())
    produto_selecionado = st.selectbox("📦 Item Específico", produtos_disponiveis)

df_filtrado = df_saidas.copy()
if ano_selecionado != 'Todos':
    df_filtrado = df_filtrado[df_filtrado['Ano'] == ano_selecionado]
if mes_selecionado != 'Todos':
    df_filtrado = df_filtrado[df_filtrado['Mês'] == mes_selecionado]
if categoria_selecionada != 'Todos':
    df_filtrado = df_filtrado[df_filtrado['Categoria'] == categoria_selecionada]
if produto_selecionado != 'Todos':
    df_filtrado = df_filtrado[df_filtrado['Produto'] == produto_selecionado]

if len(df_filtrado) == 0:
    st.warning("Não constam faturamentos no período solicitado.")
    st.stop()

receita_total = df_filtrado['Total Venda'].sum()
lucro_total = df_filtrado['Lucro'].sum()
margem_geral = (lucro_total / receita_total) * 100 if receita_total > 0 else 0

df_tendencia = df_filtrado.groupby('Zero_Data').sum(numeric_only=True).reset_index()
df_tendencia.rename(columns={'Zero_Data': 'Data'}, inplace=True)

def criar_cartao_kpi(titulo, valor, cor_fundo, df_linha, coluna_y, is_percent=False):
    texto_valor = f"{valor:.1f}%" if is_percent else f"R$ {valor:,.2f}"
    fig = go.Figure()
    if len(df_linha) > 0:
        fig.add_trace(go.Scatter(
            x=df_linha['Data'], y=df_linha[coluna_y],
            fill='tozeroy', mode='lines', line=dict(color='white', width=3),
            fillcolor='rgba(255,255,255,0.2)', hoverinfo='skip'
        ))
    fig.update_layout(
        paper_bgcolor=cor_fundo, plot_bgcolor=cor_fundo,
        margin=dict(l=0, r=0, t=0, b=0), height=200,
        xaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
        yaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
        showlegend=False,
        annotations=[
            dict(text=titulo, font=dict(size=18, color="white"), 
                 x=0.05, y=0.80, xref='paper', yref='paper', showarrow=False, xanchor='left', yanchor='bottom'),
            dict(text=f"<b>{texto_valor}</b>", font=dict(size=40, color="white"), 
                 x=0.05, y=0.40, xref='paper', yref='paper', showarrow=False, xanchor='left', yanchor='top')
        ]
    )
    return fig

st.write("")
col1, col2, col3 = st.columns(3)

with col1:
    fig_receita = criar_cartao_kpi("Receita Operacional Bruta", receita_total, "#00a2ff", df_tendencia, 'Total Venda')
    st.plotly_chart(fig_receita, use_container_width=True, config={'displayModeBar': False})

with col2:
    fig_lucro = criar_cartao_kpi("Margem de Contribuição Bruta", lucro_total, "#00d084", df_tendencia, 'Lucro')
    st.plotly_chart(fig_lucro, use_container_width=True, config={'displayModeBar': False})

with col3:
    fig_margem = criar_cartao_kpi("Rentabilidade (Margem %)", margem_geral, "#eb4ca1", df_tendencia, 'Lucro', is_percent=True)
    st.plotly_chart(fig_margem, use_container_width=True, config={'displayModeBar': False})

st.divider()
st.markdown("### 🏆 Análise Qualitativa de Retorno")

col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    st.markdown("<h4 style='color:#00a2ff; font-size:18px;'>📦 Maior Saída em Volume</h4>", unsafe_allow_html=True)
    df_qtd = df_filtrado.groupby('Produto')['Quantidade'].sum().reset_index().sort_values(by='Quantidade', ascending=True).tail(5)
    fig_qtd = px.bar(df_qtd, x='Quantidade', y='Produto', orientation='h', color_discrete_sequence=["#00a2ff"], text='Quantidade')
    fig_qtd.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=10, b=0), 
                          xaxis=dict(showgrid=True, gridcolor='#333333', title=""), yaxis=dict(title=""))
    fig_qtd.update_traces(textposition='outside', textfont=dict(color='white'))
    st.plotly_chart(fig_qtd, use_container_width=True, config={'displayModeBar': False})

with col_graf2:
    st.markdown("<h4 style='color:#00d084; font-size:18px;'>💰 Maior Conversão de Lucro</h4>", unsafe_allow_html=True)
    df_rentaveis = df_filtrado.groupby('Produto')['Lucro'].sum().reset_index().sort_values(by='Lucro', ascending=True).tail(5)
    fig_rent = px.bar(df_rentaveis, x='Lucro', y='Produto', orientation='h', color_discrete_sequence=["#00d084"], text='Lucro')
    fig_rent.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=10, b=0), 
                           xaxis=dict(showgrid=True, gridcolor='#333333', title=""), yaxis=dict(title=""))
    fig_rent.update_traces(texttemplate='R$ %{text:,.2f}', textposition='outside', textfont=dict(color='white'))
    st.plotly_chart(fig_rent, use_container_width=True, config={'displayModeBar': False})