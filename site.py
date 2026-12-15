import streamlit as st

# 1. Configuração da página
st.set_page_config(
    page_title="Gestão de Bancos",
    page_icon="🏦",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# 2. Controle de estado para o tema (Escuro por padrão)
if "tema_claro" not in st.session_state:
    st.session_state.tema_claro = False

# Definição de cores dinâmicas conforme o tema
if st.session_state.tema_claro:
    bg_gradient = "radial-gradient(circle at 20% 20%, #e2e8f0 0%, #f8fafc 60%)"
    card_bg = "#ffffff"
    card_border = "#cbd5e1"
    text_color = "#0f172a"
    subtext_color = "#475569"
    input_bg = "#f1f5f9"
    input_border = "#cbd5e1"
    btn_theme_bg = "#ffffff"
else:
    bg_gradient = "radial-gradient(circle at 15% 15%, #111c35 0%, #060913 55%, #04060d 100%)"
    card_bg = "#0c1222"
    card_border = "#1e293b"
    text_color = "#ffffff"
    subtext_color = "#94a3b8"
    input_bg = "#0f172a"
    input_border = "#1e293b"
    btn_theme_bg = "#0c1222"

# 3. CSS Personalizado para transformar o visual do Streamlit
st.markdown(f"""
<style>
    /* Esconde elementos padrão do Streamlit */
    #MainMenu, header, footer {{visibility: hidden;}}
    .block-container {{
        padding-top: 4rem;
        max-width: 440px;
    }}

    /* Fundo da página */
    .stApp {{
        background: {bg_gradient};
        color: {text_color};
    }}

    /* Logo superior estilo badge */
    .logo-wrapper {{
        display: flex;
        justify-content: center;
        margin-bottom: 1.2rem;
    }}
    .logo-box {{
        background-color: #131b2e;
        padding: 12px 16px;
        border-radius: 14px;
        border: 1px solid #1e293b;
        display: flex;
        gap: 6px;
        box-shadow: 0 10px 25px rgba(0,0,0,0.4);
    }}
    .logo-letter {{
        background: linear-gradient(135deg, #22d3ee, #06b6d4);
        color: #060913;
        font-weight: 900;
        font-size: 1.2rem;
        width: 30px;
        height: 30px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 6px;
        font-family: sans-serif;
    }}

    /* Títulos */
    .main-title {{
        text-align: center;
        font-size: 1.75rem;
        font-weight: 700;
        color: {text_color};
        margin-bottom: 0.3rem;
    }}
    .sub-title {{
        text-align: center;
        font-size: 0.88rem;
        color: {subtext_color};
        margin-bottom: 2rem;
    }}

    /* Estilização do Formulário (Card de Login) */
    [data-testid="stForm"] {{
        background-color: {card_bg};
        border: 1px solid {card_border};
        border-radius: 16px;
        padding: 2rem 1.75rem;
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.45);
        position: relative;
        overflow: hidden;
    }}
    /* Barra gradiente no topo do card */
    [data-testid="stForm"]::before {{
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, #3b82f6, #10b981);
    }}

    /* Labels e Inputs */
    .stTextInput label {{
        color: {subtext_color} !important;
        font-size: 0.82rem !important;
        font-weight: 500 !important;
    }}
    .stTextInput input {{
        background-color: {input_bg} !important;
        color: {text_color} !important;
        border: 1px solid {input_border} !important;
        border-radius: 8px !important;
        padding: 0.6rem 0.8rem !important;
    }}
    .stTextInput input:focus {{
        border-color: #3b82f6 !important;
        box-shadow: 0 0 0 1px #3b82f6 !important;
    }}

    /* Botão Entrar (Submit do Form) */
    [data-testid="stFormSubmitButton"] button {{
        width: 100%;
        background: linear-gradient(90deg, #2563eb, #1d4ed8) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.6rem !important;
        font-weight: 600 !important;
        margin-top: 0.8rem;
        transition: opacity 0.2s;
    }}
    [data-testid="stFormSubmitButton"] button:hover {{
        opacity: 0.9;
    }}

    /* Botão Tema Claro/Escuro */
    div.stButton > button {{
        width: 100%;
        background-color: {btn_theme_bg} !important;
        color: {text_color} !important;
        border: 1px solid {card_border} !important;
        border-radius: 10px !important;
        padding: 0.55rem !important;
        font-size: 0.85rem !important;
        margin-top: 0.5rem;
    }}
</style>
""", unsafe_allow_html=True)

# 4. Estrutura visual da página
st.markdown("""
<div class="logo-wrapper">
    <div class="logo-box">
        <div class="logo-letter">A</div>
        <div class="logo-letter">D</div>
    </div>
</div>
<div class="main-title">PRICING</div>
<div class="sub-title">Introduza as suas credenciais para aceder ao painel executivo</div>
""", unsafe_allow_html=True)

# Cartão de Login
with st.form("login_form"):
    usuario = st.text_input("Utilizador", placeholder="Digite o seu utilizador")
    senha = st.text_input("Palavra-passe", type="password", placeholder="Digite a sua senha")
    entrar = st.form_submit_button("Entrar")

    if entrar:
        if usuario == "admin" and senha == "1234":
            st.success("Login realizado com sucesso!")
            # Aqui você redireciona ou muda st.session_state["logado"] = True
        else:
            st.error("Utilizador ou palavra-passe inválidos.")

# Botão de alternância de tema
texto_botao = "🌙 Tema Escuro" if st.session_state.tema_claro else "☀️ Tema Claro"
if st.button(texto_botao):
    st.session_state.tema_claro = not st.session_state.tema_claro
    st.rerun()
    
import hmac
import streamlit as st

if "logado" not in st.session_state:
    st.session_state.logado = False
if "usuario_atual" not in st.session_state:
    st.session_state.usuario_atual = None


def verificar_credenciais(usuario_digitado: str, senha_digitada: str) -> bool:
    usuarios = st.secrets.get("usuarios", {})
    senha_correta = usuarios.get(usuario_digitado)
    if not senha_correta:
        return False
    return hmac.compare_digest(str(senha_digitada), str(senha_correta))


def tela_login():
    # Aqui entra o seu layout / CSS da tela PRICING
    st.markdown(
        '<div class="main-title">PRICING</div>'
        '<div class="sub-title">Introduza as suas credenciais para aceder ao painel executivo</div>',
        unsafe_allow_html=True,
    )

    with st.form("login_form", clear_on_submit=False):
        usuario = st.text_input("Utilizador", placeholder="Digite o seu utilizador").strip()
        senha = st.text_input("Palavra-passe", type="password", placeholder="Digite a sua senha")
        entrar = st.form_submit_button("Entrar")

        if entrar:
            if verificar_credenciais(usuario, senha):
                st.session_state.logado = True
                st.session_state.usuario_atual = usuario
                st.rerun()
            else:
                st.error("Utilizador ou palavra-passe inválidos.")


def painel_principal():
    col1, col2 = st.columns([6, 1])
    with col1:
        st.title("Painel de Pricing")
        st.caption(f"Sessão ativa: {st.session_state.usuario_atual}")
    with col2:
        if st.button("Sair"):
            st.session_state.logado = False
            st.session_state.usuario_atual = None
            st.rerun()

    # Coloque aqui as tabelas, cálculos, filtros ou gráficos do sistema
    st.write("Conteúdo protegido carregado com sucesso.")


if not st.session_state.logado:
    tela_login()
else:
    painel_principal()
