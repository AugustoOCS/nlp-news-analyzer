"""
services/nlp_processor.py — Módulo de Processamento de Linguagem Natural (PLN)

Responsabilidades:
  - Análise de sentimento via Sabiá-4 (Maritaca AI)
  - Geração de resumo automático via Sabiá-4
  - Extração de palavras-chave e tópicos

Pipeline:
  texto_limpo → analyze_sentiment() → {classificacao, confianca, justificativa}
  texto_limpo → gerar_resumo()      → {resumo, palavras_chave, topicos}
"""

import requests
import json
import time


# ─────────────────────────────────────────────────────────────────────────────
#  CONFIGURAÇÃO DA API MARITACA (SABIÁ-4)
# ─────────────────────────────────────────────────────────────────────────────

MARITACA_URL = "https://chat.maritaca.ai/api/chat/completions"
MARITACA_MODEL = "sabiá-4"


def _call_sabia(messages: list, api_key: str, max_tokens: int = 600,
                temperature: float = 0.2) -> str:
    """
    Função base para chamadas à API do Sabiá-4.
    Retorna o conteúdo textual da resposta ou string vazia em caso de erro.
    """
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    payload = {
        "model": MARITACA_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    try:
        resp = requests.post(MARITACA_URL, headers=headers, json=payload, timeout=45)
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"].strip()
    except requests.exceptions.Timeout:
        raise RuntimeError("Timeout na comunicação com o Sabiá-4. Tente novamente.")
    except requests.exceptions.HTTPError as e:
        raise RuntimeError(f"Erro HTTP na API Sabiá-4: {e}")
    except Exception as e:
        raise RuntimeError(f"Erro ao comunicar com Sabiá-4: {e}")


# ─────────────────────────────────────────────────────────────────────────────
#  ANÁLISE DE SENTIMENTO
# ─────────────────────────────────────────────────────────────────────────────

SYSTEM_SENTIMENTO = """Você é um especialista em Processamento de Linguagem Natural (PLN) com foco em análise de conteúdo jornalístico.

Sua tarefa é analisar o sentimento de uma notícia e retornar um JSON com os seguintes campos:

{
  "classificacao": "Positivo" | "Negativo" | "Neutro",
  "confianca": "Alta" | "Média" | "Baixa",
  "justificativa": "Explicação objetiva em 2-3 frases do por que o sentimento foi classificado assim, com base no conteúdo da notícia."
}

Critérios de classificação para conteúdo jornalístico:
- Positivo: notícias sobre conquistas, avanços, resultados favoráveis, acordos, melhorias, otimismo, crescimento, soluções.
- Negativo: notícias sobre crises, catástrofes, conflitos, denúncias, quedas, problemas graves, tragédias, fracassos.
- Neutro: notícias informativas/descritivas sem carga emocional predominante, comunicados, dados factuais, balanços equilibrados.

IMPORTANTE: Responda APENAS com o JSON válido, sem markdown, sem texto adicional."""


def analisar_sentimento(texto: str, api_key: str, idioma: str = None) -> dict:
    """
    Realiza análise de sentimento de uma notícia via Sabiá-4.

    Args:
        texto: Texto limpo da notícia
        api_key: Chave da API Maritaca
        idioma: Idioma forçado (opcional)

    Returns:
        dict com: classificacao, confianca, justificativa
    """
    # Trunca texto para 2000 caracteres para evitar tokens excessivos
    texto_truncado = texto[:2000]

    instrucao_idioma = f"\nO texto está em {idioma}." if idioma else ""

    mensagens = [
        {"role": "system", "content": SYSTEM_SENTIMENTO},
        {
            "role": "user",
            "content": (
                f"Analise o sentimento da seguinte notícia jornalística:{instrucao_idioma}\n\n"
                f"NOTÍCIA:\n{texto_truncado}\n\n"
                f"Retorne apenas o JSON com classificacao, confianca e justificativa."
            ),
        },
    ]

    try:
        resposta = _call_sabia(mensagens, api_key, max_tokens=300, temperature=0.1)

        # Remove marcadores de código se o modelo os incluiu
        if "```" in resposta:
            resposta = resposta.split("```")[1]
            if resposta.startswith("json"):
                resposta = resposta[4:]
        resposta = resposta.strip()

        resultado = json.loads(resposta)

        # Validação e normalização
        classificacao = resultado.get("classificacao", "Neutro")
        if classificacao not in ("Positivo", "Negativo", "Neutro"):
            # Fallback por keywords
            classificacao = _fallback_sentimento(resposta)

        return {
            "classificacao": classificacao,
            "confianca": resultado.get("confianca", "Média"),
            "justificativa": resultado.get("justificativa", ""),
        }

    except json.JSONDecodeError:
        # Se não conseguiu parsear JSON, tenta extrair a classificação do texto
        classificacao = _fallback_sentimento(resposta if 'resposta' in dir() else "")
        return {
            "classificacao": classificacao,
            "confianca": "Baixa",
            "justificativa": "Análise realizada por fallback textual.",
        }
    except Exception as e:
        return {
            "classificacao": "Neutro",
            "confianca": "Baixa",
            "justificativa": f"Erro na análise: {str(e)[:100]}",
        }


def _fallback_sentimento(texto: str) -> str:
    """Extrai sentimento por palavras-chave como fallback."""
    t = texto.lower()
    if "positivo" in t:
        return "Positivo"
    elif "negativo" in t:
        return "Negativo"
    return "Neutro"


# ─────────────────────────────────────────────────────────────────────────────
#  GERAÇÃO DE RESUMO
# ─────────────────────────────────────────────────────────────────────────────

SYSTEM_RESUMO = """Você é um especialista em sumarização de conteúdo jornalístico com Processamento de Linguagem Natural (PLN).

Sua tarefa é analisar uma notícia e retornar um JSON estruturado com:

{
  "resumo": "Resumo do conteúdo conforme a profundidade solicitada.",
  "palavras_chave": ["palavra1", "palavra2", "palavra3", "palavra4", "palavra5"],
  "topicos": ["Tópico Principal", "Tópico Secundário", "Área Temática"]
}

Instruções:
- resumo: Escreva em português, de forma clara e objetiva, no mesmo idioma do pedido.
- palavras_chave: Liste entre 4 e 6 termos mais relevantes da notícia.
- topicos: Liste entre 2 e 4 grandes áreas temáticas da notícia (ex: Política, Economia, Tecnologia, Saúde, etc.)

IMPORTANTE: Responda APENAS com o JSON válido, sem markdown, sem texto adicional."""


PROFUNDIDADE_MAP = {
    "Breve": "Escreva um resumo BREVE com no máximo 2-3 frases, capturando apenas a informação principal.",
    "Padrão": "Escreva um resumo PADRÃO com 1 parágrafo de 4-6 frases, cobrindo os pontos essenciais da notícia.",
    "Detalhado": (
        "Escreva um resumo DETALHADO com 2 parágrafos cobrindo: contexto, fatos principais, "
        "consequências e relevância da notícia."
    ),
}


def gerar_resumo(texto: str, api_key: str, profundidade: str = "Padrão",
                 idioma: str = None) -> dict:
    """
    Gera resumo automático de uma notícia via Sabiá-4.

    Args:
        texto: Texto limpo da notícia
        api_key: Chave da API Maritaca
        profundidade: "Breve", "Padrão" ou "Detalhado"
        idioma: Idioma forçado (opcional)

    Returns:
        dict com: resumo, palavras_chave, topicos
    """
    # Trunca texto para não exceder tokens
    texto_truncado = texto[:3000]
    instrucao_prof = PROFUNDIDADE_MAP.get(profundidade, PROFUNDIDADE_MAP["Padrão"])
    instrucao_idioma = f"\nO texto está em {idioma}. Responda em português." if idioma else "\nResponda em português."

    mensagens = [
        {"role": "system", "content": SYSTEM_RESUMO},
        {
            "role": "user",
            "content": (
                f"Analise a notícia abaixo e gere o resumo estruturado.{instrucao_idioma}\n\n"
                f"Instrução de profundidade: {instrucao_prof}\n\n"
                f"NOTÍCIA:\n{texto_truncado}\n\n"
                f"Retorne apenas o JSON com resumo, palavras_chave e topicos."
            ),
        },
    ]

    try:
        resposta = _call_sabia(mensagens, api_key, max_tokens=600, temperature=0.3)

        # Remove marcadores de código
        if "```" in resposta:
            resposta = resposta.split("```")[1]
            if resposta.startswith("json"):
                resposta = resposta[4:]
        resposta = resposta.strip()

        resultado = json.loads(resposta)

        # Normalização
        palavras = resultado.get("palavras_chave", [])
        if isinstance(palavras, str):
            palavras = [p.strip() for p in palavras.split(",") if p.strip()]

        topicos = resultado.get("topicos", [])
        if isinstance(topicos, str):
            topicos = [t.strip() for t in topicos.split(",") if t.strip()]

        return {
            "resumo": resultado.get("resumo", "Resumo não disponível."),
            "palavras_chave": palavras[:6],
            "topicos": topicos[:4],
        }

    except json.JSONDecodeError:
        # Fallback: retorna o texto da resposta como resumo
        return {
            "resumo": resposta[:500] if 'resposta' in dir() else "Erro na geração do resumo.",
            "palavras_chave": [],
            "topicos": [],
        }
    except Exception as e:
        return {
            "resumo": f"Erro ao gerar resumo: {str(e)[:100]}",
            "palavras_chave": [],
            "topicos": [],
        }
