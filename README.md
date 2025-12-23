# GitHub AI Search

**GitHub AI Search** is a powerful tool that allows you to "chat" with any GitHub repository. It ingests the codebase, creates embeddings, and lets you ask questions about the code using an LLM (Large Language Model).

## Features

- **Ingest GitHub Repositories**: meaningful code analysis by cloning and ingesting code from any public (or private, with a token) GitHub repository.
- **Multi-Language Support**: Supports a wide range of programming languages including Python, JavaScript, TypeScript, Java, Go, C++, and many more.
- **Smart Querying**: Uses RAG (Retrieval-Augmented Generation) to find relevant code snippets and answer your questions accurately.
- **Flexible AI Integration**: Supports both OpenAI (e.g., GPT-4o) and OpenRouter (for using various other models like Llama 3, Claude, etc.).

## Prerequisites

- Python 3.8+
- Git installed on your system.

## Installation

1.  **Clone this repository**:
    ```bash
    git clone <your-repo-url>
    cd github-ai-search
    ```

2.  **Create and activate a virtual environment** (recommended):
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Configuration

Create a `.env` file in the root directory effectively by copying the example or setting the following variables:

```env
# Required for cloning private repos or higher rate limits
GITHUB_PERSONAL_ACCESS_TOKEN=your_github_token

# Choose one provider:

# Option 1: OpenAI
OPENAI_API_KEY=your_openai_api_key

# Option 2: OpenRouter (Optional, for other models)
OPENROUTER_API_KEY=your_openrouter_api_key
# Optional: Set specific models for OpenRouter
EMBEDDING_MODEL=openai/text-embedding-3-small
LLM_MODEL=openai/gpt-4o
```

## Usage

### 1. Ingest a Repository

First, you need to "ingest" the code. This downloads the repo and creates a searchable database.

```bash
python ingest.py <owner/repo> [--branch <branch_name>]
```

**Example:**
```bash
python ingest.py langchain-ai/langchain --branch master
```

This will:
- Clone `https://github.com/langchain-ai/langchain.git` into `./repo`.
- Process the files.
- Save the vector database to `./chroma_db`.

### 2. Ask Questions

Once ingested, you can ask questions about the codebase.

```bash
python query.py "<your question>"
```

**Example:**
```bash
python query.py "How does the AgentExecutor class work?"
```

## Project Structure

- `ingest.py`: Script to clone repo, split text, and create embeddings.
- `query.py`: Script to query the database and generate answers.
- `requirements.txt`: Python dependencies.
- `.env`: API keys and configuration (excluded from git).
- `dataset/`: (Generated) Stores the cloned repository temporarily.
- `chroma_db/`: (Generated) Stores the vector database.
- `repo/`: (Generated) Stores the cloned repository.

## Supported Languages

The tool automatically detects and processes files with the following extensions:
`.py`, `.js`, `.jsx`, `.ts`, `.tsx`, `.java`, `.go`, `.cpp`, `.cc`, `.cxx`, `.h`, `.hpp`, `.c`, `.cs`, `.rb`, `.rs`, `.scala`, `.swift`, `.kt`, `.php`, `.lua`, `.pl`, `.html`, `.md`, `.sol`
