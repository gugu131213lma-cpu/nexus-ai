import json
from pathlib import Path

ARQUIVO = Path(__file__).parent / "plugins.json"


def carregar_plugins():
    with open(ARQUIVO, "r", encoding="utf-8-sig") as arquivo:
        return json.load(arquivo)


def salvar_plugins(dados):
    with open(ARQUIVO, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=4)


def listar_plugins():
    return carregar_plugins()["plugins"]


def ativar_plugin(plugin_id, ativo):
    dados = carregar_plugins()

    for plugin in dados["plugins"]:
        if plugin["id"] == plugin_id:
            plugin["ativo"] = ativo
            salvar_plugins(dados)
            return True

    return False
