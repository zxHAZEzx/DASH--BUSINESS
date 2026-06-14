import sys
import os
import streamlit as st

caminho_raiz = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
if caminho_raiz not in sys.path:
    sys.path.append(caminho_raiz)

from utils.produtos_utils import carregar_produtos
from utils.entradas_utils import registrar_entrada, carregar_entradas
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
st.title(f"📥 Entradas de {termo_estoque} - {nicho_atual}")

if st.button("⬅️ Retornar ao Menu Principal"):
    st.switch_page("app.py")

df_produtos = carregar_produtos(nicho_atual)

with st.expander("Registrar Nova Entrada", expanded=True):
    if len(df_produtos) > 0:
        lista_produtos = df_produtos["Nome"].tolist()
        with st.form("form_entradas", clear_on_submit=True):
            produto_selecionado = st.selectbox("Item Selecionado", lista_produtos)
            quantidade = st.number_input("Quantidade Recebida", min_value=1, step=1)
            submit = st.form_submit_button("Confirmar Entrada", use_container_width=True)
            
            if submit:
                sucesso, mensagem = registrar_entrada(produto_selecionado, quantidade, nicho_atual)
                if sucesso:
                    st.success(mensagem)
                    st.rerun()
                else:
                    st.error(mensagem)
    else:
        st.warning("Não há cadastros ativos nesta área. Acesse a aba de cadastros primeiro.")

st.divider()
st.subheader("Histórico de Entradas")
df_entradas = carregar_entradas(nicho_atual)
if len(df_entradas) > 0:
    st.metric("Volume Total Recebido", f"{df_entradas['Quantidade'].sum()} unidades")
    st.dataframe(df_entradas[['Data', 'Produto', 'Quantidade']], use_container_width=True, hide_index=True)
else:
    st.info("Nenhuma entrada registrada nesta área de atuação.")