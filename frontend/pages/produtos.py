import sys
import os
import streamlit as st

caminho_raiz = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
if caminho_raiz not in sys.path:
    sys.path.append(caminho_raiz)

from utils.produtos_utils import (
    carregar_produtos,
    salvar_produto,
    atualizar_produto,
    excluir_produto,
    valor_total_estoque,
    produto_mais_caro,
    menor_estoque
)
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
st.title(f"📦 Gestão de Cadastros e {termo_estoque} - {nicho_atual}")

if st.button("⬅️ Retornar ao Menu Principal"):
    st.switch_page("app.py")

df_produtos = carregar_produtos(nicho_atual)

with st.expander("➕ Novo Cadastro"):
    with st.form("form_cadastro_produto", clear_on_submit=True):
        nome = st.text_input("Identificação do Item")
        marca = st.text_input("Marca / Fabricante")
        categoria = st.text_input("Categoria")
        
        col1_cad, col2_cad, col3_cad = st.columns(3)
        with col1_cad:
            preco_compra = st.number_input("Custo de Aquisição", min_value=0.0)
        with col2_cad:
            preco_venda = st.number_input("Preço de Venda", min_value=0.0)
        with col3_cad:
            estoque = st.number_input("Volume Inicial", min_value=0, step=1)

        if st.form_submit_button("Salvar Registro", type="primary"):
            if nome.strip() == "":
                st.warning("A identificação do item é obrigatória.")
            else:
                salvar_produto(nome, marca, categoria, preco_compra, preco_venda, estoque, nicho_atual)
                st.success("Cadastro efetuado com sucesso.")
                st.rerun()

with st.expander("✏️ Editar Registro"):
    if len(df_produtos) > 0:
        produto_selecionado = st.selectbox("Item", df_produtos["Nome"].tolist(), key="edit_select")
        dados_atuais = df_produtos[df_produtos["Nome"] == produto_selecionado].iloc[0]
        
        with st.form("form_edicao_produto"):
            nome_edit = st.text_input("Identificação", value=dados_atuais["Nome"])
            marca_edit = st.text_input("Marca / Fabricante", value=dados_atuais["Marca"])
            categoria_edit = st.text_input("Categoria", value=dados_atuais["Categoria"])
            
            col1_ed, col2_ed, col3_ed = st.columns(3)
            with col1_ed:
                preco_compra_edit = st.number_input("Custo de Aquisição", min_value=0.0, value=float(dados_atuais["Preço Compra"]))
            with col2_ed:
                preco_venda_edit = st.number_input("Preço de Venda", min_value=0.0, value=float(dados_atuais["Preço Venda"]))
            with col3_ed:
                estoque_edit = st.number_input("Volume Atual", min_value=0, value=int(dados_atuais["Estoque"]))

            if st.form_submit_button("Atualizar Dados"):
                sucesso = atualizar_produto(produto_selecionado, nome_edit, marca_edit, categoria_edit, preco_compra_edit, preco_venda_edit, estoque_edit, nicho_atual)
                if sucesso:
                    st.success("Dados atualizados com sucesso.")
                    st.rerun()
                else:
                    st.error("Erro ao atualizar os dados.")
    else:
        st.info("Não há itens registrados para edição.")

with st.expander("🗑️ Exclusão de Registro"):
    if len(df_produtos) > 0:
        with st.form("form_excluir_produto"):
            col_del1, col_del2 = st.columns([3, 1])
            with col_del1:
                produto_para_excluir = st.selectbox("Item", df_produtos["Nome"].tolist(), key="del_prod")
                st.warning("Atenção: A exclusão do registro é irreversível.")
            with col_del2:
                st.write("")
                st.write("")
                if st.form_submit_button("Confirmar Exclusão"):
                    sucesso = excluir_produto(produto_para_excluir, nicho_atual)
                    if sucesso:
                        st.success("Registro excluído permanentemente.")
                        st.rerun()
                    else:
                        st.error("Falha ao remover o registro.")
    else:
        st.info("Não há itens registrados para exclusão.")

st.divider()

if len(df_produtos) > 0:
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total de Cadastros", len(df_produtos))
    with col2:
        v_total = valor_total_estoque(nicho_atual)
        st.metric("Capital Imobilizado", f"R$ {v_total:,.2f}")
    with col3:
        st.metric("Nível Mais Crítico", menor_estoque(nicho_atual))

    st.subheader(f"Catálogo de {termo_estoque}")
    st.dataframe(df_produtos, use_container_width=True, hide_index=True)
else:
    st.info("O sistema não possui cadastros ativos.")