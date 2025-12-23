# RAG Architecture Implementation Plan for Code Analysis

This document outlines the plan to build a "Chat with your Code" application using Retrieval Augmented Generation (RAG). Since you are new to AI engineering, I have included a "Concepts" section to explain the terminology before diving into the steps.

## 1. Core Concepts: What are we building?

We are building a pipeline that lets an LLM (Like GPT-4 or Claude) "read" a specific codebase so it can answer questions about it. LLMs have a limit on how much text they can read at once (context window), so we can't just paste an entire repository into ChatGPT. Instead, we use **RAG**.

### Key Terminology

*   **RAG (Retrieval-Augmented Generation)**: A technique where we first *Retrieve* relevant information from a database and then use that information to *Augment* the prompt sent to the LLM to *Generate* an answer.
*   **Vector (Embedding)**: Computers don't understand text meaning; they understand numbers. An "Embedding" turns a piece of text (like a python function) into a long list of numbers (a vector) that represents its *semantic meaning*. Code that does similar things will have similar vectors.
*   **Vector Database (ChromaDB)**: A special database designed to store these vectors. It allows us to perform "Semantic Search" (finding code that *means* the same thing as your question) rather than just keyword search.
*   **LangChain**: A Python framework that acts as "glue" code. It helps connect different parts: loading files, splitting text, talking to OpenAI, and talking to the Vector Database.
*   **LLM (Large Language Model)**: The brain (GPT-4o or Claude 3.5 Sonnet). It takes the user's question + the code snippets we found and writes the final answer.

---

## 2. Architecture Overview

We will build a pipeline with three main layers:

1.  **Ingestion Layer (The "Study" Phase)**
    *   **Goal**: Turn code files into searchable vectors.
    *   **Process**: Clone Repo -> Filter Files (.py, etc) -> Split Code into Chunks -> Create Embeddings -> Save to ChromaDB.
    
2.  **Retrieval Layer (The "Search" Phase)**
    *   **Goal**: Find the right code for a user's question.
    *   **Process**: User Question -> Convert to Vector -> Search ChromaDB for "nearest neighbors" (most similar code chunks).
    
3.  **Generation Layer (The "Answer" Phase)**
    *   **Goal**: Explain the code to the user.
    *   **Process**: Combine (User Question + Retrieved Code) -> Send to LLM -> Get Explanation.

---

## 3. Implementation Steps

We will follow your suggested phased approach.

### Prerequisites
Before starting, ensure you have:
*   A Python installed (3.12+ recommended).
*   An OpenAI API Key (for embeddings and GPT-4o).
*   (Optional) Anthropic API Key if you want to use Claude 3.5 Sonnet.

### Phase 1: The Minimum Viable Product (MVP)
**Goal**: A script that indexes a repo and lets you ask one question from the terminal.

1.  **Environment Setup**:
    *   Create a virtual environment.
    *   Install: `langchain`, `langchain-community`, `langchain-openai`, `chromadb`, `gitpython`.
2.  **Ingestion Script (`ingest.py`)**:
    *   Use `GithubRepositoryLoader` to pull code.
    *   Use `RecursiveCharacterTextSplitter.from_language` (Python) to chop code into understandable logic blocks (keeping functions together).
    *   Use `OpenAIEmbeddings` (model=`text-embedding-3-small`) to turn chunks into vectors.
    *   Save them into a local folder using `Chroma`.
3.  **Query Script (`query.py`)**:
    *   Load the `Chroma` database from disk.
    *   Take a user input string.
    *   Perform a similarity search.
    *   Send the results to GPT-4o via a `RetrievalQA` chain (or simple prompt construction).

### Phase 2: Optimizing for Code Intelligence
**Goal**: Make the AI smarter by giving it more context.

1.  **Add Metadata**:
    *   Modify the ingestion to ensure every chunk knows its `source` (file path) and `start_line`.
    *   This helps the LLM cite its sources: "I found this in `auth.py`".
2.  **Multi-Query Retriever**:
    *   Implement an intermediate step where the LLM rewrites the user's question 3 times to find better matches.
3.  **Context Injection**:
    *   Create a text representation of the file directory tree and pass it to the LLM system prompt so it understands the project structure.

### Phase 3: The User Interface
**Goal**: A nice web page to interact with.

1.  **Streamlit Setup**:
    *   Install `streamlit`.
    *   Create `app.py`.
2.  **Features**:
    *   Input field for GitHub URL.
    *   "Index" button to run the ingestion.
    *   Chat interface to talk to the code.

---

## 4. Next Steps
Once you confirm you understand this plan, I can help you start **Phase 1** by setting up the environment and writing the `ingest.py` script.
