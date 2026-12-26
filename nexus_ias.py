import os
import requests
import anthropic


def perguntar_ollama(mensagens):
    resposta = requests.post(
        "http://localhost:11434/api/chat",
        json={
            "model": "llama3.2:3b",
            "messages": mensagens,
            "stream": False
        },
        timeout=240
    )
    resposta.raise_for_status()
    return resposta.json()["message"]["content"]


def perguntar_claude(mensagens):
    chave = os.getenv("ANTHROPIC_API_KEY")

    if not chave:
        raise ValueError("Chave da API do Claude não configurada.")

    cliente = anthropic.Anthropic(api_key=chave)

    sistema = "\n".join(
        m["content"] for m in mensagens
        if m["role"] == "system"
    )

    historico = [
        {"role": m["role"], "content": m["content"]}
        for m in mensagens
        if m["role"] in ("user", "assistant")
    ]

    resposta = cliente.messages.create(
        model="claude-sonnet-5-6",
        max_tokens=2048,
        system=sistema,
        messages=historico
    )

    return "".join(
        bloco.text for bloco in resposta.content
        if bloco.type == "text"
    )