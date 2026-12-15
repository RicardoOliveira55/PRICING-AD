import hmac
import time
from pathlib import Path

import streamlit as st

AQUI = Path(__file__).parent


def _favicon():
    try:
        from PIL import Image

        return Image.open(AQUI / "assets" / "favicon.png")
    except Exception:
        return "🏦"


# O layout muda conforme o estado: login centralizado / painel em tela larga.
_logado = st.session_state.get("logado", False)
st.set_page_config(
    page_title="PRICING",
    page_icon=_favicon(),
    layout="wide" if _logado else "centered",
    initial_sidebar_state="expanded" if _logado else "collapsed",
)

if "logado" not in st.session_state:
    st.session_state.logado = False
if "usuario_atual" not in st.session_state:
    st.session_state.usuario_atual = None
if "tema_claro" not in st.session_state:
    st.session_state.tema_claro = False
if "tentativas" not in st.session_state:
    st.session_state.tentativas = 0
if "bloqueado_ate" not in st.session_state:
    st.session_state.bloqueado_ate = 0.0

MAX_TENTATIVAS = 5
BLOQUEIO_SEGUNDOS = 60


def verificar_credenciais(usuario_digitado: str, senha_digitada: str) -> bool:
    usuarios = st.secrets.get("usuarios", {})
    senha_correta = usuarios.get(usuario_digitado)
    if not senha_correta:
        return False
    # Comparação em bytes: compare_digest com str só aceita ASCII.
    return hmac.compare_digest(
        str(senha_digitada).encode("utf-8"), str(senha_correta).encode("utf-8")
    )


def aplicar_estilo(claro: bool):
    if claro:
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

    st.markdown(
        f"""
        <style>
            #MainMenu, header, footer {{visibility: hidden;}}

            .block-container {{
                padding-top: 3.5rem;
                padding-bottom: 2rem;
                max-width: 460px;
                margin: 0 auto;
            }}

            .stApp {{
                background: {bg_gradient};
                color: {text_color};
            }}

            .logo-wrapper {{
                display: flex;
                justify-content: center;
                margin-bottom: 1.25rem;
            }}

            .logo-box {{
                background-color: #131b2e;
                padding: 12px 16px;
                border-radius: 14px;
                border: 1px solid #1e293b;
                display: flex;
                gap: 8px;
                box-shadow: 0 10px 25px rgba(0, 0, 0, 0.45);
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

            .main-title {{
                text-align: center;
                font-size: 1.85rem;
                font-weight: 700;
                color: {text_color};
                margin-bottom: 0.35rem;
            }}

            .sub-title {{
                text-align: center;
                font-size: 0.9rem;
                color: {subtext_color};
                margin-bottom: 2rem;
            }}

            [data-testid="stForm"] {{
                background-color: {card_bg};
                border: 1px solid {card_border};
                border-radius: 16px;
                padding: 2rem 1.75rem;
                box-shadow: 0 20px 40px rgba(0, 0, 0, 0.45);
                position: relative;
                overflow: hidden;
                width: 100%;
            }}

            [data-testid="stForm"]::before {{
                content: "";
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                height: 3px;
                background: linear-gradient(90deg, #3b82f6, #10b981);
            }}

            .stTextInput label {{
                color: {subtext_color} !important;
                font-size: 0.85rem !important;
                font-weight: 500 !important;
            }}

            .stTextInput input {{
                background-color: {input_bg} !important;
                color: {text_color} !important;
                border: 1px solid {input_border} !important;
                border-radius: 8px !important;
                padding: 0.65rem 0.85rem !important;
            }}

            .stTextInput input:focus {{
                border-color: #3b82f6 !important;
                box-shadow: 0 0 0 1px #3b82f6 !important;
            }}

            [data-testid="stFormSubmitButton"] button {{
                width: 100% !important;
                background: linear-gradient(90deg, #2563eb, #1d4ed8) !important;
                color: #ffffff !important;
                border: none !important;
                border-radius: 8px !important;
                padding: 0.65rem 1rem !important;
                font-weight: 600 !important;
                margin-top: 0.85rem !important;
            }}

            [data-testid="stFormSubmitButton"] button:hover {{
                opacity: 0.92;
            }}

            div[data-testid="stButton"] {{
                width: 100% !important;
                display: flex;
                justify-content: center;
                margin-top: 0.75rem;
            }}

            div[data-testid="stButton"] > button {{
                width: 100% !important;
                background-color: {btn_theme_bg} !important;
                color: {text_color} !important;
                border: 1px solid {card_border} !important;
                border-radius: 10px !important;
                padding: 0.6rem 1rem !important;
                font-size: 0.88rem !important;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def tela_login():
    aplicar_estilo(st.session_state.tema_claro)

    st.markdown(
        """
        <div class="logo-wrapper">
            <div class="logo-box">
                <div class="logo-letter">A</div>
                <div class="logo-letter">D</div>
            </div>
        </div>
        <div class="main-title">PRICING</div>
        <div class="sub-title">Introduza as suas credenciais para aceder ao painel executivo</div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("login_form", clear_on_submit=False):
        usuario = st.text_input(
            "Utilizador",
            placeholder="Digite o seu utilizador",
            key="login_usuario",
        ).strip()
        senha = st.text_input(
            "Palavra-passe",
            type="password",
            placeholder="Digite a sua senha",
            key="login_senha",
        )
        entrar = st.form_submit_button("Entrar")

        if entrar:
            agora = time.time()
            if agora < st.session_state.bloqueado_ate:
                restante = int(st.session_state.bloqueado_ate - agora) + 1
                st.error(f"Muitas tentativas. Aguarde {restante}s e tente novamente.")
            elif verificar_credenciais(usuario, senha):
                st.session_state.logado = True
                st.session_state.usuario_atual = usuario
                st.session_state.tentativas = 0
                st.rerun()
            else:
                st.session_state.tentativas += 1
                if st.session_state.tentativas >= MAX_TENTATIVAS:
                    st.session_state.tentativas = 0
                    st.session_state.bloqueado_ate = agora + BLOQUEIO_SEGUNDOS
                st.error("Utilizador ou palavra-passe inválidos.")

    texto_botao = "🌙 Tema Escuro" if st.session_state.tema_claro else "☀️ Tema Claro"
    if st.button(texto_botao, key="btn_alternar_tema"):
        st.session_state.tema_claro = not st.session_state.tema_claro
        st.rerun()


def sair():
    st.session_state.logado = False
    st.session_state.usuario_atual = None
    st.session_state.pop("ultima_execucao", None)
    st.rerun()


if not st.session_state.logado:
    tela_login()
else:
    import painel

    painel.render(st.session_state.usuario_atual, sair)
