import sys
import os
import streamlit as st

# Ajusta caminhos do projeto
caminho_raiz = os.path.abspath(os.path.join(os.path.dirname(__file__), '../'))
if caminho_raiz not in sys.path:
    sys.path.append(caminho_raiz)

from utils.nichos_utils import carregar_nichos_customizados, salvar_nicho_customizado
from utils.auth_utils import cadastrar_usuario, autenticar_usuario, salvar_nicho_do_usuario

st.set_page_config(
    page_title="Business Dash", 
    page_icon="📊", 
    layout="wide", 
    initial_sidebar_state="collapsed"
)

# Esconder o menu lateral padrão do Streamlit
st.markdown("""
    <style>
    [data-testid="collapsedControl"] {display: none;}
    [data-testid="stSidebar"] {display: none;}
    </style>
""", unsafe_allow_html=True)

# Inicializar variáveis de sessão
if "usuario_logado" not in st.session_state: 
    st.session_state["usuario_logado"] = None
if "nicho" not in st.session_state: 
    st.session_state["nicho"] = None

# --- FLUXO DE LOGIN E CADASTRO ---
if st.session_state["usuario_logado"] is None:
    st.title("🔐 Controle de Acesso — Business Dash")
    
    tab_login, tab_cadastro = st.tabs(["🔑 Acessar Painel", "📝 Criar Nova Conta"])
    
    with tab_login:
        with st.form("form_login"):
            usuario_input = st.text_input("Usuário")
            senha_input = st.text_input("Senha", type="password")
            if st.form_submit_button("Entrar no Sistema", use_container_width=True):
                user_data = autenticar_usuario(usuario_input, senha_input)
                if user_data:
                    st.session_state["usuario_logado"] = user_data
                    if user_data["username"].lower() != "admin" and user_data["nicho"]:
                        st.session_state["nicho"] = user_data["nicho"]
                    st.rerun()
                else:
                    st.error("Nome de usuário ou senha incorretos.")
                    
    with tab_cadastro:
        with st.form("form_cadastro"):
            novo_user = st.text_input("Escolha um Nome de Usuário")
            nova_senha = st.text_input("Defina uma Senha", type="password")
            if st.form_submit_button("Concluir Cadastro", use_container_width=True):
                if novo_user.strip() == "" or nova_senha.strip() == "":
                    st.warning("Preencha todos os campos.")
                else:
                    sucesso, msg = cadastrar_usuario(novo_user, nova_senha)
                    if sucesso: 
                        st.success(msg)
                    else: 
                        st.error(msg)
    st.stop()

# --- PAINEL AUTENTICADO ---
user_atual = st.session_state["usuario_logado"]
username = user_atual["username"]

col_user, col_logout = st.columns([8, 2])
with col_user: 
    st.markdown(f"👤 Utilizador Ativo: **{username}**")
with col_logout:
    if st.button("🚪 Terminar Sessão", use_container_width=True):
        st.session_state["usuario_logado"] = None
        st.session_state["nicho"] = None
        st.rerun()

mostrar_seletor = (st.session_state["nicho"] is None)

# --- ESCOLHA DE NICHO ---
if mostrar_seletor:
    st.divider()
    st.subheader("📁 Direcionamento de Logística")
    col1, col2, col3 = st.columns(3)
    nicho_escolhido = None

    if col1.button("💻 Informática", use_container_width=True): nicho_escolhido = "Informática"
    if col2.button("📚 Literatura", use_container_width=True): nicho_escolhido = "Literatura"
    if col3.button("🚗 Automobilismo", use_container_width=True): nicho_escolhido = "Automobilismo"

    nichos_salvos = carregar_nichos_customizados()
    if nichos_salvos:
        st.write("")
        cols = st.columns(4)
        for idx, nicho_item in enumerate(nichos_salvos):
            with cols[idx % 4]:
                if st.button(f"📁 {nicho_item}", use_container_width=True): nicho_escolhido = nicho_item

    st.write("")
    col_input, col_btn = st.columns([3, 1])
    with col_input: 
        novo_nicho = st.text_input("Novo nicho", label_visibility="collapsed", placeholder="Ex: Roupas...")
    with col_btn:
        if st.button("Registrar e Acessar", use_container_width=True):
            if novo_nicho.strip() != "":
                salvar_nicho_customizado(novo_nicho.strip())
                nicho_escolhido = novo_nicho.strip()

    if nicho_escolhido:
        st.session_state["nicho"] = nicho_escolhido
        if username.lower() != "admin":
            salvar_nicho_do_usuario(username, nicho_escolhido)
        st.rerun()

# --- MENU DE NAVEGAÇÃO DO NICHO ---
if st.session_state["nicho"] is not None:
    st.divider()
    st.header(f"🚀 Painel Consolidado — {st.session_state['nicho']}")
    
    # Linha corrigida com as 5 colunas devidamente criadas
    c1, c2, c3, c4, c5 = st.columns(5)
    
    if c1.button("📈 Lucratividade", use_container_width=True): st.switch_page("pages/lucratividade.py")
    if c2.button("📦 Produtos", use_container_width=True): st.switch_page("pages/produtos.py")
    if c3.button("📥 Entradas", use_container_width=True): st.switch_page("pages/entradas.py")
    if c4.button("📤 Saídas", use_container_width=True): st.switch_page("pages/saidas.py")
    if c5.button("🔄 Movimentação", use_container_width=True): st.switch_page("pages/movimentacao.py")
            
    if username.lower() == "admin":
        st.write("")
        if st.button("🔄 Alternar Nicho (Modo Admin)", type="secondary", use_container_width=True):
            st.session_state["nicho"] = None
            st.rerun()