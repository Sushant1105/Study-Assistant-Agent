# Study Agent

An AI agent that answers questions using a calculator, web search and my study notes. Built from scratch to learn how agents work.

## Features

- **Tool use:** the model chooses between calculator tools, web search (DuckDuckGo) and notes search
- **Agent loop:** built with LangGraph; it keeps using tools until it can answer
- **Notes search (RAG):** finds the most relevant parts of PDF's using embeddings
- **Memory:** remembers follow-up questions within a chat
- **Chat history:** start new chats and resume previous ones in the web app, saved in SQLite
- **Error handling:** tool errors go back to the model, and a step limit stops endless loops
- **Web chat:** Streamlit page with PDF upload
- **Page numbers:** answers from a PDF can cite the page

## How it works

```mermaid
flowchart LR
    Q[Question] --> A[Agent: LLM]
    A -->|needs a tool| T[Tools]
    T -->|result| A
    A -->|no tool needed| R[Answer]
```

## Tech stack

Python, LangGraph, LangChain, Groq (`openai/gpt-oss-20b`), sentence-transformers (`all-MiniLM-L6-v2`), SQLite, Streamlit

## Run it

Commands are for Windows PowerShell.

```powershell
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
```

Create a `.env` file with your [Groq](https://console.groq.com) key:

```
GROQ_API_KEY=your_key_here
```

Start the web app:

```powershell
streamlit run app.py
```

Or use the terminal version, and type `exit` to quit:

```powershell
python agent.py
```

## Example questions

- What is 12 plus 30, then multiplied by 7?
- According to my notes, how does the agent remember things?
- Who won IPL 2026?

## What I learned

- The model only requests a tool; the program runs it.
- Giving a model a tool is not enough: the system message must tell it when to use it.
- Smaller chunks did not automatically give better search results.

## Limitations

- Searches one PDF at a time, and cannot read scanned PDFs
- The uploaded PDF is not saved with a chat, so it must be uploaded again after a restart
- There are no user accounts, so anyone using the running app can see all chats
- The loaded PDF is shared by all users of a running app
- Web search can fail or return incomplete results
- Answers can be wrong, so check important facts

## Evaluation

13 test questions, checking tool choice and an expected keyword.

- Correct tool: 12/13
- Correct answer: 12/13

The model sometimes does simple addition itself instead of using the tool.
One keyword check was too strict and was corrected.

## Next steps

- Separate PDF storage for each user
- Larger test set, including page number checks
- Demo video