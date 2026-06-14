import sys
import os
import streamlit as st

caminho_raiz = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
if caminho_raiz not in sys.path:
    sys.path.append(caminho_raiz)

from utils.produtos_utils import carregar_produtos
from utils.saidas_utils import registrar_saida, carregar_saidas

st.set_page_config(layout="wide", initial_sidebar_state="collapsed")
st.markdown('<style>[data-testid="collapsedControl"] {display: none;} [data-testid="stSidebar"] {display: none;}</style>', unsafe_allow_html=True)

if "usuario_logado" not in st.session_state or st.session_state["usuario_logado"] is None:
    st.error("Acesso restrito. Efetue o login para continuar.")
    st.stop()

nicho_atual = st.session_state.get("nicho")
if not nicho_atual:
    st.warning("Selecione uma área de atuação na página inicial.")
    st.stop()

st.title(f"📤 Saídas e Faturamento - {nicho_atual}")

if st.button("⬅️ Retornar ao Menu Principal"):
    st.switch_page("app.py")

df_produtos = carregar_produtos(nicho_atual)

with st.expander("Registrar Nova Saída", expanded=True):
    if len(df_produtos) > 0:
        produtos_com_stock = df_produtos[df_produtos["Estoque"] > 0]
        
        if len(produtos_com_stock) > 0:
            lista_produtos = produtos_com_stock["Nome"].tolist()
            
            with st.form("form_saidas", clear_on_submit=True):
                produto_selecionado = st.selectbox("Item Selecionado", lista_produtos)
                quantidade = st.number_input("Quantidade Faturada", min_value=1, step=1)
                submit = st.form_submit_button("Confirmar Saída", use_container_width=True)
                
                if submit:
                    sucesso, mensagem = registrar_saida(produto_selecionado, quantidade, nicho_atual)
                    if sucesso:
                        st.success(mensagem)
                        st.rerun()
                    else:
                        st.error(mensagem)
        else:
            st.warning("Todos os itens estão esgotados nesta área de atuação.")
    else:
        st.info("Não há cadastros ativos nesta área.")

st.divider()
st.subheader("Histórico de Faturamento")
df_saidas = carregar_saidas(nicho_atual)

if len(df_saidas) > 0:
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Receita Bruta", f"R$ {df_saidas['Total Venda'].sum():,.2f}")
    with col2:
        st.metric("Lucro Operacional", f"R$ {df_saidas['Lucro'].sum():,.2f}")
    st.dataframe(df_saidas, use_container_width=True, hide_index=True)
else:
    st.info("Nenhum histórico de saídas registrado nesta área.")