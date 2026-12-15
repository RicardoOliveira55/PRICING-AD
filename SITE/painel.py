import datetime as dt

import pandas as pd
import streamlit as st

import execucoes as ex

STATUS = {
    "executando": "⏳ Executando",
    "concluida": "✅ Concluída",
    "alertas": "⚠️ Com alertas",
    "erro": "❌ Erro",
}


# ----------------------------------------------------------------------
# Estilo (mesma paleta do login)
# ----------------------------------------------------------------------
def estilo_painel():
    st.markdown(
        """
        <style>
            #MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDeployButton"] {visibility: hidden;}
            header[data-testid="stHeader"] {background: transparent;}

            .stApp {
                background: radial-gradient(circle at 15% 15%, #111c35 0%, #060913 55%, #04060d 100%);
                color: #ffffff;
            }
            .block-container {padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1200px;}

            [data-testid="stSidebar"] {background-color: #0c1222; border-right: 1px solid #1e293b;}

            .logo-box {
                background-color: #131b2e; padding: 10px 14px; border-radius: 14px;
                border: 1px solid #1e293b; display: inline-flex; gap: 8px;
                box-shadow: 0 10px 25px rgba(0,0,0,.45);
            }
            .logo-letter {
                background: linear-gradient(135deg, #22d3ee, #06b6d4); color: #060913;
                font-weight: 900; font-size: 1.05rem; width: 28px; height: 28px;
                display: flex; align-items: center; justify-content: center;
                border-radius: 6px; font-family: sans-serif;
            }
            .page-title {font-size: 1.85rem; font-weight: 700; margin: 0;}
            .page-sub {color: #94a3b8; font-size: .9rem; margin-bottom: 1.2rem;}

            [data-testid="stMetric"] {
                background-color: #0c1222; border: 1px solid #1e293b; border-radius: 14px;
                padding: .9rem 1.1rem;
            }
            [data-testid="stMetricLabel"] {color: #94a3b8;}

            .stTabs [data-baseweb="tab-list"] {gap: .4rem; border-bottom: 1px solid #1e293b;}
            .stTabs [data-baseweb="tab"] {color: #94a3b8; padding: .6rem 1rem;}
            .stTabs [aria-selected="true"] {color: #ffffff;}

            .stTextInput input, .stDateInput input, [data-baseweb="select"] > div {
                background-color: #0f172a !important; border-color: #1e293b !important;
                border-radius: 8px !important;
            }
            [data-testid="stFileUploaderDropzone"] {
                background-color: #0c1222; border: 1px dashed #334155; border-radius: 14px;
            }

            .stButton > button, [data-testid="stDownloadButton"] > button {
                width: 100%; border-radius: 10px; border: 1px solid #1e293b;
                background-color: #0c1222; color: #ffffff; padding: .55rem 1rem;
            }
            .stButton > button:hover, [data-testid="stDownloadButton"] > button:hover {
                border-color: #3b82f6; color: #ffffff;
            }
            .stButton > button[kind="primary"] {
                background: linear-gradient(90deg, #2563eb, #1d4ed8); border: none; font-weight: 600;
            }
            [data-testid="stDataFrame"] {border: 1px solid #1e293b; border-radius: 12px; overflow: hidden;}
        </style>
        """,
        unsafe_allow_html=True,
    )


# ----------------------------------------------------------------------
# Auxiliares
# ----------------------------------------------------------------------
def _dt(iso):
    return dt.datetime.fromisoformat(iso) if iso else None


def _fmt_dh(iso):
    d = _dt(iso)
    return d.strftime("%d/%m/%Y %H:%M") if d else "-"


def _fmt_data(iso):
    return dt.date.fromisoformat(iso).strftime("%d/%m/%Y") if iso else "-"


def _fmt_dur(s):
    if s is None:
        return "-"
    return f"{s:.1f}s" if s < 60 else f"{int(s // 60)}min {int(s % 60)}s"


def _rotulo(meta):
    return (f"{_fmt_dh(meta['inicio'])} · {meta['script']} · {meta['convenio']} · "
            f"{STATUS.get(meta['status'], meta['status'])}")


@st.cache_data(show_spinner="Lendo planilha...")
def _analisar(chave, nome, conteudo):
    return ex.analisar_planilha(chave, nome, conteudo)


def _botoes_download(usuario, meta, ctx):
    arquivos = meta.get("arquivos", {})
    if not arquivos:
        return
    cols = st.columns(len(arquivos))
    for col, (tipo, nome) in zip(cols, arquivos.items()):
        dados = ex.ler_arquivo(usuario, meta["id"], nome)
        with col:
            if dados is None:
                st.caption(f"{tipo}: arquivo indisponível")
                continue
            st.download_button(
                f"⬇ {tipo}", dados, file_name=nome,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key=f"dl_{ctx}_{meta['id']}_{tipo}",
            )
            st.caption(nome)
    c1, c2, _ = st.columns([1, 1, 2])
    with c1:
        st.download_button(
            "📦 Baixar todos (.zip)", ex.zip_bytes(usuario, meta["id"]),
            file_name=f"{meta['script']}_{meta['convenio']}_{meta['id']}.zip".replace(" ", "_"),
            mime="application/zip", key=f"zip_{ctx}_{meta['id']}",
        )
    with c2:
        origem = ex.ler_origem_bytes(usuario, meta["id"])
        if origem:
            st.download_button(
                "📄 Planilha original", origem, file_name=meta["arquivo_origem"],
                key=f"orig_{ctx}_{meta['id']}",
            )


def _detalhe(usuario, meta, ctx):
    st.markdown(
        f"**{STATUS.get(meta['status'], meta['status'])}** · {meta['script']} · "
        f"{meta['convenio']} · vigência {_fmt_data(meta['vigencia'])} · "
        f"{_fmt_dh(meta['inicio'])} · {_fmt_dur(meta.get('duracao_s'))}"
    )
    st.caption(f"Planilha: {meta['arquivo_origem']}")

    if meta["status"] == "executando":
        st.info("Execução em andamento.")
        return
    if meta["status"] == "erro":
        st.error(meta.get("erro", "Erro desconhecido."))
        if meta.get("traceback"):
            with st.expander("Detalhes técnicos"):
                st.code(meta["traceback"])
        return

    r = meta["resumo"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Linhas na origem", r["linhas_origem"])
    c2.metric("Regras", r["regras"])
    c3.metric("Entidade", r["entidade"])
    c4.metric("Tabela", r["tabela"])

    if r.get("por_op"):
        st.caption("Linhas por operação: " + " · ".join(f"{k}: {v}" for k, v in r["por_op"].items()))

    if r["problemas"]:
        if r["erros"]:
            st.error(f"{r['erros']} linha(s) com erro foram gravadas com 0 em todos os campos. "
                     "Corrija ou remova essas linhas antes de importar.")
        with st.expander(f"⚠️ {len(r['problemas'])} ponto(s) para verificar", expanded=True):
            for p in r["problemas"][:30]:
                st.markdown(f"- {p}")
            if len(r["problemas"]) > 30:
                st.caption(f"... e mais {len(r['problemas']) - 30}")
    else:
        st.success("Validações OK (sem pendências).")

    _botoes_download(usuario, meta, ctx)


# ----------------------------------------------------------------------
# Abas
# ----------------------------------------------------------------------
def aba_executar(usuario):
    if "uploader_key" not in st.session_state:
        st.session_state.uploader_key = 0

    c1, c2 = st.columns([1, 2])
    with c1:
        chave = st.selectbox("Script / Banco", list(ex.SCRIPTS))
        st.caption(ex.SCRIPTS[chave]["descricao"])
    with c2:
        arquivo = st.file_uploader(
            "Planilha de condições comerciais do banco (.xlsx)",
            type=["xlsx", "xlsm"], key=f"up_{st.session_state.uploader_key}",
        )

    if arquivo is not None:
        conteudo = arquivo.getvalue()
        try:
            info = _analisar(chave, arquivo.name, conteudo)
        except Exception as e:  # noqa
            st.error(f"Não foi possível ler a planilha: {e}")
            return

        st.success(f"Planilha lida: {info['linhas']} linhas de dados.")
        p1, p2 = st.columns(2)
        with p1:
            opcoes = info["convenios"] or ["INSS"]
            conv_sel = st.selectbox("Convênio", opcoes)
            conv_outro = st.text_input("Ou digite outro convênio (opcional)")
            convenio = conv_outro.strip() or conv_sel
        with p2:
            vigencia = st.date_input("Data (vigência)", value=dt.date.today(), format="DD/MM/YYYY")
            if info["data_arquivo"]:
                st.caption(f"Início no arquivo do banco: {info['data_arquivo']:%d/%m/%Y}")

        if len(info["convenios"]) > 1:
            st.warning(
                f"A planilha tem {len(info['convenios'])} empregadores "
                f"({', '.join(info['convenios'][:4])}). Todas as linhas serão gravadas "
                "com o convênio escolhido."
            )

        mod = ex.carregar(chave)
        destinos = mod.destinos("", convenio, dt.datetime.combine(vigencia, dt.time()))
        st.caption("Arquivos que serão gerados:")
        st.code("\n".join(p.lstrip("/\\") for p in destinos.values()), language=None)

        b1, b2, _ = st.columns([1, 1, 2])
        with b1:
            executar = st.button("▶ Executar conversão", type="primary")
        with b2:
            if st.button("Limpar"):
                st.session_state.uploader_key += 1
                st.rerun()

        if executar:
            if not convenio:
                st.warning("Informe o convênio.")
            else:
                with st.status("Executando conversão...", expanded=True) as status:
                    st.write("Lendo a planilha, aplicando as regras e gerando os arquivos...")
                    meta = ex.executar(chave, usuario, arquivo.name, conteudo, convenio, vigencia)
                    if meta["status"] == "erro":
                        status.update(label="A conversão falhou", state="error")
                    else:
                        status.update(label="Conversão concluída", state="complete", expanded=False)
                st.session_state.ultima_execucao = meta["id"]

    ult = st.session_state.get("ultima_execucao")
    meta = ex.obter(usuario, ult) if ult else None
    if meta:
        st.divider()
        st.subheader("Resultado da última execução")
        _detalhe(usuario, meta, "exec")


def aba_acompanhamento(usuario):
    metas = ex.listar(usuario)
    if not metas:
        st.info("Nenhuma execução ainda. Use a aba **Nova execução**.")
        return

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Execuções", len(metas))
    k2.metric("Concluídas", sum(m["status"] == "concluida" for m in metas))
    k3.metric("Com alertas", sum(m["status"] == "alertas" for m in metas))
    k4.metric("Com erro", sum(m["status"] == "erro" for m in metas))

    f1, f2 = st.columns(2)
    with f1:
        filtro_status = st.multiselect("Status", list(STATUS), format_func=STATUS.get)
    with f2:
        filtro_script = st.multiselect("Banco", sorted({m["script"] for m in metas}))
    visiveis = [m for m in metas
                if (not filtro_status or m["status"] in filtro_status)
                and (not filtro_script or m["script"] in filtro_script)]

    if not visiveis:
        st.info("Nenhuma execução com esses filtros.")
        return

    df = pd.DataFrame([{
        "Data/Hora": _fmt_dh(m["inicio"]),
        "Banco": m["script"],
        "Convênio": m["convenio"],
        "Vigência": _fmt_data(m["vigencia"]),
        "Planilha": m["arquivo_origem"],
        "Status": STATUS.get(m["status"], m["status"]),
        "Linhas": m.get("resumo", {}).get("linhas_origem", "-"),
        "Duração": _fmt_dur(m.get("duracao_s")),
    } for m in visiveis])
    st.dataframe(df, hide_index=True)

    st.subheader("Detalhes")
    escolhido = st.selectbox("Execução", visiveis, format_func=_rotulo)
    _detalhe(usuario, escolhido, "acomp")

    with st.expander("Excluir esta execução"):
        st.caption("Remove a planilha enviada e os arquivos gerados. Não dá para desfazer.")
        ok = st.checkbox("Confirmo a exclusão", key=f"conf_{escolhido['id']}")
        if st.button("🗑 Excluir", disabled=not ok, key=f"del_{escolhido['id']}"):
            ex.excluir(usuario, escolhido["id"])
            if st.session_state.get("ultima_execucao") == escolhido["id"]:
                st.session_state.pop("ultima_execucao", None)
            st.rerun()


def aba_arquivos(usuario):
    metas = [m for m in ex.listar(usuario) if m.get("arquivos")]
    if not metas:
        st.info("Nenhum arquivo gerado ainda.")
        return

    tipos = st.multiselect("Tipo de arquivo", ex.TIPOS)
    linhas = [(m, tipo, nome) for m in metas for tipo, nome in m["arquivos"].items()
              if not tipos or tipo in tipos]
    st.caption(f"{len(linhas)} arquivo(s). Mostrando os 40 mais recentes.")

    for m, tipo, nome in linhas[:40]:
        dados = ex.ler_arquivo(usuario, m["id"], nome)
        c1, c2, c3 = st.columns([2, 5, 2])
        c1.write(_fmt_dh(m["inicio"]))
        c2.write(nome)
        with c3:
            if dados is None:
                st.caption("indisponível")
            else:
                st.download_button(
                    "⬇ Baixar", dados, file_name=nome,
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    key=f"arq_{m['id']}_{tipo}",
                )


# ----------------------------------------------------------------------
# Entrada
# ----------------------------------------------------------------------
def render(usuario, sair):
    estilo_painel()

    with st.sidebar:
        st.markdown(
            '<div class="logo-box"><div class="logo-letter">A</div>'
            '<div class="logo-letter">D</div></div>',
            unsafe_allow_html=True,
        )
        st.markdown("### PRICING")
        st.caption(f"Sessão ativa: {usuario}")
        st.write("")
        if st.button("Sair", key="btn_sair"):
            sair()

    st.markdown('<p class="page-title">PRICING</p>', unsafe_allow_html=True)
    st.markdown('<p class="page-sub">Execução de scripts, acompanhamento e download dos arquivos</p>',
                unsafe_allow_html=True)

    t1, t2, t3 = st.tabs(["▶ Nova execução", "📊 Acompanhamento", "📁 Arquivos gerados"])
    with t1:
        aba_executar(usuario)
    with t2:
        aba_acompanhamento(usuario)
    with t3:
        aba_arquivos(usuario)
