
import streamlit as st
import requests
import json
from nexus_ias import perguntar_ollama, perguntar_claude
from pathlib import Path
from datetime import datetime

# CONFIGURAÇÃO
st.set_page_config(
    page_title="NEXUS AI",
    page_icon="🤖",
    layout="wide"
)

BASE_DIR = Path(__file__).parent
PLUGIN_FILE = BASE_DIR / "plugins" / "plugins.json"

# ESTILO
st.markdown("""
<style>
.stApp {
    background: #0b0d12;
    color: #f2f3f5;
}
[data-testid="stSidebar"] {
    background: #11151d;
}
.block-container {
    max-width: 1050px;
    padding-top: 2rem;
    padding-bottom: 7rem;
}
h1, h2, h3, p, label {
    color: #f2f3f5;
}
.stChatInput textarea {
    background: #171c27 !important;
    color: white !important;
}
[data-testid="stChatMessage"] {
    background: #151a24;
    border-radius: 15px;
    padding: 12px;
    margin-bottom: 12px;
}
.stButton button {
    border-radius: 12px;
    min-height: 42px;
}
</style>
""", unsafe_allow_html=True)

# PERSONALIDADE DA NEXUS
SYSTEM_PROMPT = {
    "role": "system",
    "content": """
Você é a NEXUS AI ULTIMATE.

Você é uma assistente multifuncional especializada em:
programação, criação de sites, imagens, vídeos,
edição, estudos, tecnologia e tarefas gerais.

Responda em português brasileiro.
Seja inteligente, criativa, amigável e paciente.

Não diga que executou tarefas sem realmente executá-las.
Explique suas limitações e priorize ferramentas gratuitas.
Peça autorização antes de ações importantes.
"""
}

# GERENCIADOR DE PLUGINS
def carregar_plugins():
    try:
        with open(PLUGIN_FILE, "r", encoding="utf-8-sig") as arquivo:
            return json.load(arquivo)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"nome": "NEXUS AI", "versao": "2.0", "plugins": []}


def salvar_plugins(dados):
    PLUGIN_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(PLUGIN_FILE, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=4)


def atualizar_plugin(plugin_id, ativo):
    dados = carregar_plugins()

    for plugin in dados["plugins"]:
        if plugin["id"] == plugin_id:
            plugin["ativo"] = ativo
            salvar_plugins(dados)
            return


# CONVERSAS
if "conversations" not in st.session_state:
    st.session_state.conversations = [
        {"title": "Nova conversa", "messages": []}
    ]

if "current" not in st.session_state:
    st.session_state.current = 0

if "pagina" not in st.session_state:
    st.session_state.pagina = "Chat"

def new_chat():
    st.session_state.conversations.append(
        {"title": "Nova conversa", "messages": []}
    )
    st.session_state.current = len(
        st.session_state.conversations
    ) - 1
    st.session_state.pagina = "Chat"


def abrir_chat(indice):
    st.session_state.current = indice
    st.session_state.pagina = "Chat"

# MENU LATERAL
with st.sidebar:
    st.markdown("# 🤖 NEXUS AI")
    st.caption("Sua inteligência artificial pessoal")
    st.divider()

    pagina = st.radio(
        "Navegação",
        ["Chat", "Plugins"],
        key="pagina"
    )

    st.divider()

    st.button(
        "＋ Nova conversa",
        use_container_width=True,
        on_click=new_chat
    )

    st.markdown("### Histórico")

    for i, conversation in enumerate(
        st.session_state.conversations
    ):
        st.button(
            conversation["title"][:28],
            key=f"chat_{i}",
            use_container_width=True,
            on_click=abrir_chat,
            args=(i,)
        )

        st.divider()
    st.markdown("### 🧠 Escolher inteligência")

    modelo_escolhido = st.selectbox(
        "Modelo",
        [
            "NEXUS Llama 3.2",
            "Claude API",
            "Claude Web (gratuito)"
        ]
    )

    if modelo_escolhido == "Claude Web (gratuito)":
        st.link_button(
            "Abrir Claude gratuito",
            "https://claude.ai/"
        )
        
# PÁGINA DE PLUGINS
if pagina == "Plugins":
    st.title("🧩 NEXUS PLUGINS")
    st.write("Gerencie as ferramentas da sua inteligência artificial.")
    st.info(
        "Ativar um plugin nesta tela habilita seu cadastro. "
        "A integração real depende da instalação e configuração "
        "de cada ferramenta."
    )

    dados = carregar_plugins()
    plugins = dados.get("plugins", [])

    if not plugins:
        st.warning("Nenhum plugin cadastrado.")
    else:
        st.subheader("Seus plugins")

        for plugin in plugins:
            with st.container(border=True):
                col1, col2 = st.columns([4, 1])

                with col1:
                    st.markdown(f"### {plugin['nome']}")
                    st.write(plugin.get("descricao", "Sem descrição"))
                    st.caption(
                        "Categoria: " +
                        plugin.get("categoria", "Geral")
                    )

                with col2:
                    ativo = st.toggle(
                        "Ativado",
                        value=plugin.get("ativo", False),
                        key=f"toggle_{plugin['id']}"
                    )

                    if ativo != plugin.get("ativo", False):
                        atualizar_plugin(plugin["id"], ativo)
                        st.rerun()

    st.divider()
    st.caption(
        "Mais integrações poderão ser adicionadas futuramente."
    )


# PÁGINA DE CHAT
else:
    conversation = st.session_state.conversations[
        st.session_state.current
    ]
    messages = conversation["messages"]

    st.title("🤖 NEXUS AI")
    st.caption("Sua inteligência artificial pessoal")

    if not messages:
        st.markdown("### Olá! Como posso ajudar?")
        st.caption(
            "Converse comigo sobre seus projetos, estudos e tecnologia."
        )

    for message in messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Converse com a NEXUS...")
    
if prompt:
    messages.append({
        "role": "user",
        "content": prompt
    })

    if len(messages) == 1:
        conversation["title"] = prompt[:28]

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("NEXUS está pensando..."):
            try:
                mensagens_ia = [SYSTEM_PROMPT] + messages

                if modelo_escolhido == "NEXUS Llama 3.2":
                    resposta = perguntar_ollama(mensagens_ia)

                elif modelo_escolhido == "Claude API":
                    resposta = perguntar_claude(mensagens_ia)

                else:
                    resposta = (
                        "Para usar o Claude gratuito, "
                        "clique em 'Abrir Claude gratuito' no menu lateral."
                    )

                st.markdown(resposta)

                messages.append({
                    "role": "assistant",
                    "content": resposta
                })

            except Exception as erro:
                st.error(f"Erro ao consultar a inteligência artificial: {erro}")


    
