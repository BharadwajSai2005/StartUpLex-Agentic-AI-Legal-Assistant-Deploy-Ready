# ⚖️ StartupLex: Agentic AI Legal Assistant for Startup Founders

StartupLex is a web app that helps early-stage founders explore legal questions about Indian law. It uses retrieval-augmented generation (RAG) over four Acts and a LangChain tool-calling agent.

🔗 **Live demo:** https://startuplex-agentic-ai-legal-assistant.onrender.com/

> The free server sleeps when idle, so the first visit can take about a minute.

## 🚀 Features

- 💬 **Legal Q&A** using passages retrieved from the Companies Act (2013), Indian Contract Act (1872), IT Act (2000) and Digital Personal Data Protection Act (2023)
- 📝 **Document drafting**, such as non-disclosure agreements
- 🔍 **Contract review** of text pasted into the chat
- ✅ **Compliance checklists**
- 🌐 **Web search** through DuckDuckGo for information outside the four Acts
- 🔐 **User accounts** with JWT authentication and saved, per-user chat history

PDF upload is disabled, because uploads would share one search index across all users.

## 🛠️ Tech Stack

| Area | Tools |
|---|---|
| Backend | Python, Flask, Gunicorn |
| Database | PostgreSQL on Supabase (SQLite for local development) |
| AI | LangChain, GPT-OSS 20B on the Groq API |
| Retrieval | FAISS, FastEmbed (`all-MiniLM-L6-v2`), PyMuPDF |
| Frontend | HTML, CSS, JavaScript, marked.js, DOMPurify |
| Hosting | Render |

## ⚙️ How It Works

1. The browser sends the question with a JWT token.
2. The server checks the token and that the chat belongs to the user.
3. For questions other than drafting, review and checklist requests, the closest passages are retrieved from FAISS.
4. The agent answers, calling a tool if needed.
5. The question and answer are saved.

The Acts are split at section headings, and each chunk is labelled with its Act and section.

## 📊 Evaluation

Retrieval was measured on 20 natural-language questions.

| Measure | Fixed-size chunks | Section-wise chunks |
|---|---|---|
| hit@4 | 12/20 | 13/20 |
| MRR | 0.42 | 0.47 |

Retrieval is weakest on the Contract Act. Answer accuracy and faithfulness have not been formally measured.

## 📦 Run Locally

Requires Python 3.11 and a free [Groq API key](https://console.groq.com).

```bash
git clone https://github.com/BharadwajSai2005/StartUpLex-Agentic-AI-Legal-Assistant-Deploy-Ready.git
cd StartUpLex-Agentic-AI-Legal-Assistant-Deploy-Ready
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
python -m pip install -r requirements.txt
```

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
SECRET_KEY=a_long_random_string
# Optional: leave out to use a local SQLite file
DATABASE_URL=your_supabase_session_pooler_string
```

Start the app and open http://localhost:5000:

```bash
python app.py
```

## 📚 Rebuild the Search Index

Put the PDFs in `RAG/data/`, then run:

```bash
python RAG/data_ingestion.py
```

This replaces the existing index.

## 🗂️ Project Structure

```
├── app.py                  # Flask routes, authentication, page serving
├── rag_service.py          # Retrieval, agent and tools
├── db.py                   # Users, chat sessions and messages
├── index.html              # Sign in and sign up
├── query.html              # Chat interface
├── requirements.txt
└── RAG/
    ├── data/               # Source PDFs
    ├── data_ingestion.py   # Builds the index
    └── legal_faiss_db/     # FAISS index
```

## 🚧 Limitations

- Answers can be incomplete or wrong.
- The app does not track when each legal provision takes effect. Much of the DPDP Act takes effect on 13 May 2027.
- Free hosting and API tiers limit speed and usage.

---

⚠️ **Legal disclaimer:** This project is for education and initial guidance only. It is not legal advice. Consult a qualified lawyer before acting.
