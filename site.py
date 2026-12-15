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
        bg = "radial-gradient(circle at 20% 10%, #e8eef8 0%, #f1f5fa 55%, #f4f7fb 100%)"
        card_bg = "#ffffff"
        card_border = "#d8e0ea"
        text_color = "#0f172a"
        subtext_color = "#475569"
        label_color = "#334155"
        input_bg = "#0f1320"          # no tema claro os campos continuam escuros
        input_border = "#0f1320"
        input_text = "#f1f5f9"
        placeholder = "#94a3b8"
        btn_theme_bg = "#f8fafc"
        btn_theme_border = "#cbd5e1"
        card_shadow = "0 10px 30px rgba(15, 23, 42, 0.10)"
        logo_bg = "#ffffff"
        logo_border = "#d8e0ea"
        logo_shadow = "0 6px 18px rgba(15, 23, 42, 0.10)"
        entrar_bg = "linear-gradient(90deg, #2563eb, #1d4ed8)"
        entrar_shadow = "0 6px 18px rgba(37, 99, 235, 0.30)"
    else:
        bg = (
            "radial-gradient(circle at 85% 88%, rgba(88, 51, 160, 0.20) 0%, transparent 42%), "
            "radial-gradient(circle at 12% 18%, #12203d 0%, #060913 55%, #04060d 100%)"
        )
        card_bg = "#0c1222"
        card_border = "#1e293b"
        text_color = "#ffffff"
        subtext_color = "#8ba3c7"
        label_color = "#94a3b8"
        input_bg = "#0f172a"
        input_border = "#1e293b"
        input_text = "#ffffff"
        placeholder = "#94a3b8"
        btn_theme_bg = "#0c1222"
        btn_theme_border = "#1e293b"
        card_shadow = "0 20px 40px rgba(0, 0, 0, 0.45)"
        logo_bg = "#131b2e"
        logo_border = "#1e293b"
        logo_shadow = "0 10px 25px rgba(0, 0, 0, 0.45)"
        entrar_bg = "linear-gradient(90deg, #3b82f6, #1d4ed8)"
        entrar_shadow = "0 6px 20px rgba(37, 99, 235, 0.40)"

    st.markdown(
        f"""
        <style>
            #MainMenu, header, footer {{visibility: hidden;}}

            .stApp {{
                background: {bg};
                color: {text_color};
            }}

            /* coluna central: o cartão fica com 442px de largura */
            .block-container {{
                padding-top: 3.5rem;
                padding-bottom: 2rem;
                padding-left: 1rem;
                padding-right: 1rem;
                max-width: calc(442px + 2rem);
                margin: 0 auto;
            }}

            /* ---------- LOGO AD ---------- */
            .logo-wrapper {{
                display: flex;
                justify-content: center;
            }}
            .logo-box {{
                background-color: {logo_bg};
                padding: 14px 17px;
                border-radius: 16px;
                border: 1px solid {logo_border};
                display: flex;
                gap: 3px;
                box-shadow: {logo_shadow};
            }}
            .logo-box svg {{
                display: block;
                width: 40px;
                height: 37px;
                background: #00e5ff;
            }}
            .logo-box svg:first-child {{
                border-radius: 6px 0 0 6px;
            }}
            .logo-box svg:last-child {{
                border-radius: 0 6px 6px 0;
            }}

            /* ---------- TÍTULO E SUBTÍTULO ---------- */
            [data-testid="stHeading"] h1 {{
                text-align: center;
                font-size: 1.85rem !important;
                font-weight: 700 !important;
                line-height: 1.2 !important;
                color: {text_color} !important;
                padding: 2rem 0 18px 0 !important;
                margin: 0 !important;
            }}
            .sub-title {{
                text-align: center;
                font-size: 0.9rem;
                line-height: 1.6;
                color: {subtext_color};
                margin-bottom: 20px;
            }}

            /* ---------- CARTÃO (formulário) ---------- */
            [data-testid="stForm"] {{
                background-color: {card_bg};
                border: 1px solid {card_border};
                border-radius: 20px;
                padding: 1.95rem 1.75rem 1.55rem 1.75rem;
                box-shadow: {card_shadow};
                position: relative;
                overflow: hidden;
                width: 100%;
            }}

            /* listra azul -> roxo -> verde no topo do cartão */
            [data-testid="stForm"]::before {{
                content: "";
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                height: 3px;
                background: linear-gradient(90deg, #3b82f6 0%, #8b5cf6 50%, #10b981 100%);
            }}

            .stTextInput [data-testid="stWidgetLabel"] {{
                padding-bottom: 3px;
            }}
            .stTextInput label, .stTextInput label p {{
                color: {label_color} !important;
                font-size: 0.85rem !important;
                font-weight: 600 !important;
            }}

            /* todas as camadas do campo recebem a mesma cor de fundo */
            .stTextInput [data-testid="stTextInputRootElement"],
            .stTextInput [data-baseweb="input"],
            .stTextInput [data-baseweb="base-input"],
            .stTextInput [data-baseweb="input"] > div,
            .stTextInput [data-baseweb="input"] button {{
                background-color: {input_bg} !important;
            }}
            .stTextInput [data-baseweb="input"] {{
                border: 1px solid {input_border} !important;
                border-radius: 8px !important;
                height: 40px;
            }}
            .stTextInput [data-baseweb="base-input"] {{
                border-radius: 8px !important;
            }}
            .stTextInput input {{
                background-color: {input_bg} !important;
                color: {input_text} !important;
                -webkit-text-fill-color: {input_text} !important;
                border: none !important;
                padding: 0 0.85rem !important;
                font-weight: 600 !important;
            }}
            .stTextInput input::placeholder {{
                color: {placeholder} !important;
                -webkit-text-fill-color: {placeholder} !important;
                opacity: 1;
                font-weight: 600;
            }}
            .stTextInput [data-baseweb="input"]:focus-within {{
                border-color: #3b82f6 !important;
                box-shadow: 0 0 0 1px #3b82f6 !important;
            }}
            .stTextInput [data-baseweb="input"] button {{
                color: #ffffff !important;
            }}

            /* ---------- LARGURA TOTAL DOS BOTÕES ---------- */
            .st-key-btn_entrar,
            .st-key-btn_alternar_tema,
            [data-testid="stElementContainer"]:has(> [data-testid="stFormSubmitButton"]),
            [data-testid="stElementContainer"]:has(> [data-testid="stButton"]),
            [data-testid="stFormSubmitButton"],
            [data-testid="stFormSubmitButton"] > div,
            div[data-testid="stButton"] {{
                width: 100% !important;
                max-width: 100% !important;
            }}
            div[data-testid="stButton"] {{
                display: flex;
                justify-content: center;
            }}

            /* ---------- BOTÃO ENTRAR ---------- */
            [data-testid="stFormSubmitButton"] button {{
                width: 100% !important;
                min-height: 44px;
                background: {entrar_bg} !important;
                color: #ffffff !important;
                border: none !important;
                border-radius: 10px !important;
                padding: 0.65rem 1rem !important;
                font-weight: 700 !important;
                margin-top: 0.75rem !important;
                box-shadow: {entrar_shadow} !important;
            }}
            [data-testid="stFormSubmitButton"] button:hover {{
                opacity: 0.92;
            }}

            /* ---------- BOTÃO DE TEMA ---------- */
            div[data-testid="stButton"] > button {{
                width: 100% !important;
                min-height: 40px;
                background-color: {btn_theme_bg} !important;
                color: {text_color} !important;
                border: 1px solid {btn_theme_border} !important;
                border-radius: 10px !important;
                padding: 0 1rem !important;
                font-size: 0.88rem !important;
                font-weight: 500 !important;
                gap: 0.5rem;
            }}
            div[data-testid="stButton"] > button:hover {{
                border-color: #3b82f6 !important;
                color: {text_color} !important;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


LOGO_HTML = """
<div class="logo-wrapper">
  <div class="logo-box">
    <svg viewBox="0 0 40 37" xmlns="http://www.w3.org/2000/svg">
      <polyline points="12.5,26 20,11 27.5,26" fill="none" stroke="#0a1424"
                stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    <svg viewBox="0 0 40 37" xmlns="http://www.w3.org/2000/svg">
      <path d="M14 11 H20 A7.5 7.5 0 0 1 20 26 H14 Z" fill="none" stroke="#0a1424"
            stroke-width="3.6" stroke-linejoin="round"/>
    </svg>
  </div>
</div>
"""


def _botao(funcao, rotulo, **extra):
    """Botão em largura total; tenta os parâmetros novos e recua se a versão não os tiver."""
    for kw in ({"width": "stretch"}, {}):
        try:
            return funcao(rotulo, **extra, **kw)
        except TypeError:
            continue
    return funcao(rotulo)


def tela_login():
    aplicar_estilo(st.session_state.tema_claro)

    st.markdown(LOGO_HTML, unsafe_allow_html=True)
    st.title("PRICING")
    st.markdown(
        '<div class="sub-title">Introduza as suas credenciais para aceder ao painel executivo</div>',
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
        entrar = _botao(st.form_submit_button, "Entrar", key="btn_entrar")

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

    rotulo = "Tema Escuro" if st.session_state.tema_claro else "Tema Claro"
    if _botao(st.button, rotulo, icon=":material/light_mode:", key="btn_alternar_tema"):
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
