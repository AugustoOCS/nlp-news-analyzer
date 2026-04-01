# 📰 NewsAnalyzer AI

<div align="center">
  <img alt="Python Version" src="https://img.shields.io/badge/python-3.10%2B-blue?logo=python&logoColor=white">
  <img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-1.32.0%2B-FF4B4B?logo=streamlit&logoColor=white">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-green">
</div>

---

## 🇧🇷 Português

### 📖 Visão Geral

O **NewsAnalyzer AI** é uma aplicação web desenvolvida em Python com Streamlit, focada na **análise automatizada de conteúdo jornalístico utilizando Processamento de Linguagem Natural (PLN)**.

A plataforma permite extrair, processar e interpretar notícias a partir de múltiplas fontes, entregando **análise de sentimento** e **resumos estruturados** de forma automatizada por meio de modelos de linguagem.

---

### 🎯 Objetivos

* Automatizar a análise de conteúdo jornalístico
* Aplicar técnicas de Processamento de Linguagem Natural
* Integrar modelos de linguagem (LLMs) via API
* Permitir múltiplas formas de entrada de dados
* Fornecer insights estruturados de forma visual

---

### 📊 Funcionalidades

* 🌎 Extração de conteúdo via URL
* ✏️ Entrada manual de texto
* 🔍 Busca de notícias por tema (RSS)
* 💬 Análise de sentimento com justificativa
* 🧾 Geração automática de resumo
* 📊 Exibição de resultados em cards interativos
* 📤 Exportação de resultados (.txt e .json)

---

### 🏗️ Arquitetura do Sistema

O projeto segue uma arquitetura modular, separando responsabilidades em camadas:

```text
nlp-news-analyzer/
│
├── app.py                    # Entrypoint (Streamlit) e controle de navegação
│
├── views/                   # Interface do usuário
│   ├── home.py
│   └── analyzer.py
│
├── pipeline/                
│   └── news_pipeline.py     # Orquestração do fluxo de processamento
│
├── providers/               
│   └── maritaca_pln.py      # Integração com API de modelo de linguagem
│
├── services/                
│   └── news_fetcher.py      # Coleta de dados (web/RSS)
│
├── components/              
│   ├── result_card.py       # Componentes visuais
│   └── styles.py            # Estilização customizada
│
├── utils/                   
│   └── text_cleaner.py      # Tratamento e limpeza de texto
│
├── .env
├── .gitignore
├── requirements.txt
└── LICENSE
```

---

### 🔄 Fluxo de Processamento

1. **Entrada de dados** → URL, texto ou busca por tema
2. **Coleta de conteúdo** → Extração via web/RSS
3. **Limpeza de texto** → Normalização e sanitização
4. **Processamento NLP** → Envio para modelo de linguagem
5. **Renderização** → Exibição dos resultados na interface

---

### 🛠️ Tecnologias

* Python
* Streamlit
* Requests
* BeautifulSoup
* Newspaper3k
* lxml
* NLTK
* Pandas

---

### 🚀 Como Executar

#### Pré-requisitos

* Python 3.10+
* Chave de API de um provedor de LLM

#### Instalação

```bash
git clone <repository-url>
cd nlp-news-analyzer
pip install -r requirements.txt
```

#### Configuração

Crie um arquivo `.env`:

```env
MARITACA_API_KEY=sua_chave_aqui
```

#### Execução

```bash
streamlit run app.py
```

---

### 📌 Status

✔ Estável — aplicação funcional com análise automatizada de notícias

---

### 📄 Licença

Este projeto está licenciado sob a **MIT License**.

---

## 🇺🇸 English

### 📖 Overview

**NewsAnalyzer AI** is a web application built with Python and Streamlit, focused on **automated analysis of journalistic content using Natural Language Processing (NLP)**.

The platform enables users to extract, process, and interpret news from multiple sources, delivering **sentiment analysis** and **structured summaries** using language models.

---

### 🎯 Objectives

* Automate news content analysis
* Apply Natural Language Processing techniques
* Integrate LLM APIs
* Support multiple data input methods
* Deliver structured and visual insights

---

### 📊 Features

* 🌎 URL-based content extraction
* ✏️ Manual text input
* 🔍 Topic-based news search (RSS)
* 💬 Sentiment analysis with explanation
* 🧾 Automated summarization
* 📊 Interactive result cards
* 📤 Export to .txt and .json

---

### 🏗️ System Architecture

The project follows a modular architecture:

```text
nlp-news-analyzer/
├── app.py
├── views/
├── pipeline/
├── providers/
├── services/
├── components/
├── utils/
├── requirements.txt
└── LICENSE
```

---

### 🔄 Processing Flow

1. Data input (URL, text, or topic)
2. Content extraction
3. Text cleaning
4. NLP processing via API
5. UI rendering

---

### 🛠️ Technologies

* Python
* Streamlit
* Requests
* BeautifulSoup
* Newspaper3k
* lxml
* NLTK
* Pandas

---

### 🚀 Getting Started

```bash
git clone <repository-url>
cd nlp-news-analyzer
pip install -r requirements.txt
streamlit run app.py
```

---

### 📌 Status

✔ Stable — fully functional news analysis application

---

### 📄 License

This project is licensed under the **MIT License**.

---
