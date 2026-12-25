# Database Query System

[🇹🇷 Türkçe](README.md) | 🇬🇧 English

An LLM-based agent system for querying databases using natural language. Users can ask questions in natural language, and the system converts them to SQL and executes them.

```mermaid
flowchart LR
    A[👤 Query] --> B[📋 Planner] --> C[💻 Coder] --> D[⚡ Executor] --> E[✅ Verifier]
    E -->|Success| F[📊 Result]
    E -->|Retry| C
    D <--> G[(Database)]
```

## 🏗️ Architecture

| Agent | Role |
|-------|------|
| **Explorer** | Discovers and summarizes database schema |
| **Planner** | Creates query plan based on user request |
| **Coder** | Generates SQL query from the plan |
| **Verifier** | Validates results, retries if insufficient |

## ⚙️ Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set API Key

**Option A: Environment Variable (Recommended)**
```bash
# Windows PowerShell
$env:OPENROUTER_API_KEY = "your-api-key"

# Linux/Mac
export OPENROUTER_API_KEY="your-api-key"
```

**Option B: Config File**
```bash
cp config.example.json config.json
# Edit the api_key field in config.json
```

### 3. Create the Example Database
```bash
python create_example_db.py
```

To use your own database, change the `database` field in `config.json`.

## 🚀 Usage

```bash
python main.py
```

Example questions:
- "How many customers are there in each city?"
- "What is the best-selling product?"

## 🔒 Security

SQL written by the LLM is not trusted. Every query goes through these layers:

- **Read-only connection**: The database is opened with `mode=ro`, so nothing can be deleted or changed
- **Hidden columns**: Columns in `hidden_columns` are left out of the schema and cannot be queried
- **Limits**: Long-running queries are stopped and the number of returned rows is capped
- **Data privacy**: Rows are not sent to the LLM service (`share_rows_with_llm` turns this on). Your question and the table and column names are sent
- **API key**: Read from an environment variable, not included in the repo

> `hidden_columns` matches by name only. Add the sensitive columns of your own database to the list.

## 📋 Model

The default, `openrouter/free`, picks an available free model by itself. Change `model` in `config.json` to use a specific one, or `base_url` to use another OpenAI-compatible service.

## 🧪 Tests

```bash
pip install pytest
python -m pytest
```

## 📄 License

MIT
