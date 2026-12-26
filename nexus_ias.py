

import os
import streamlit as st
from groq import Groq


def perguntar_ollama(mensagens):
    chave = os.getenv("GROQ_API_KEY")

    if not chave:
        try:
            chave = st.secrets["GROQ_API_KEY"]
        except Exception:
            chave = None

    if not chave:
        raise ValueError(
            "Chave GROQ_API_KEY não configurada no Streamlit Cloud."
        )

    cliente = Groq(api_key=chave)

    resposta = cliente.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=mensagens,
        temperature=0.7,
        max_tokens=2048
    )

    return resposta.choices[0].message.content


def perguntar_claude(mensagens):
    raise ValueError(
        "Claude API ainda não foi configurado."
    )
