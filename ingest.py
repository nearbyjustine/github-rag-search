import os
import argparse
import shutil
from dotenv import load_dotenv
from langchain_community.document_loaders import GitLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter, Language
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma

# Load environment variables
load_dotenv()

# Map common extensions to LangChain Languages
EXTENSION_TO_LANGUAGE = {
    ".py": Language.PYTHON,
    ".js": Language.JS,
    ".jsx": Language.JS,
    ".ts": Language.TS,
    ".tsx": Language.TS,
    ".java": Language.JAVA,
    ".go": Language.GO,
    ".cpp": Language.CPP,
    ".cc": Language.CPP,
    ".cxx": Language.CPP,
    ".h": Language.CPP,
    ".hpp": Language.CPP,
    ".c": Language.C,
    ".cs": Language.CSHARP,
    ".rb": Language.RUBY,
    ".rs": Language.RUST,
    ".scala": Language.SCALA,
    ".swift": Language.SWIFT,
    ".kt": Language.KOTLIN,
    ".php": Language.PHP,
    ".lua": Language.LUA,
    ".pl": Language.PERL,
    ".html": Language.HTML,
    ".md": Language.MARKDOWN,
    ".sol": Language.SOL,
}

# Setup argument parser
parser = argparse.ArgumentParser(description="Ingest a GitHub repository.")
parser.add_argument("repo", help="GitHub repository in 'owner/repo' format.")
parser.add_argument("--branch", default="main", help="The branch to ingest (default: main).")
args = parser.parse_args()

repo_name = args.repo
branch = args.branch
github_token = os.getenv("GITHUB_PERSONAL_ACCESS_TOKEN")

if not github_token:
    print("Error: GITHUB_PERSONAL_ACCESS_TOKEN environment variable is not set.")
    exit(1)

# Construct repo URL with token for private access if needed
repo_url = f"https://github.com/{repo_name}.git"
if github_token:
    repo_url = f"https://{github_token}@github.com/{repo_name}.git"

print(f"Cloning repository: {repo_name} (branch: {branch})")

# Define local path for cloning
repo_path = "./repo"

# Clean up existing repo directory if it exists to ensure fresh clone
if os.path.exists(repo_path):
    shutil.rmtree(repo_path)

# Filter for files that map to a supported language
def file_filter(file_path):
    _, ext = os.path.splitext(file_path)
    return ext in EXTENSION_TO_LANGUAGE

# 1. Load context using GitLoader (Clones the repo)
loader = GitLoader(
    repo_path=repo_path,
    clone_url=repo_url,
    branch=branch,
    file_filter=file_filter
)

try:
    documents = loader.load()
    print(f"Loaded {len(documents)} documents.")
except Exception as e:
    print(f"Error loading documents: {e}")
    exit(1)

if not documents:
    print("No documents found. Check the repository name, branch, and ensure it contains supported code files.")
    exit(0)

# 2. Split Context
# Group documents by language
docs_by_language = {}
for doc in documents:
    _, ext = os.path.splitext(doc.metadata["source"])
    lang = EXTENSION_TO_LANGUAGE.get(ext)
    if lang:
        if lang not in docs_by_language:
            docs_by_language[lang] = []
        docs_by_language[lang].append(doc)

texts = []

# Process each language group with its specific splitter
for lang, lang_docs in docs_by_language.items():
    print(f"Splitting {len(lang_docs)} documents for language: {lang.value}")
    splitter = RecursiveCharacterTextSplitter.from_language(
        language=lang,
        chunk_size=2000,
        chunk_overlap=200,
    )
    texts.extend(splitter.split_documents(lang_docs))

# Handle generic/fallback if we decided to allow non-mapped files (currently we filter strictly)
# If we wanted to support all files, we'd need a generic list and splitter here.

print(f"Total split chunks: {len(texts)}")

# TODO: Handle chunk size limit

# 3. Embed & Save
print("Creating embeddings and saving to Chroma...")

# Check for OpenRouter configuration
if os.getenv("OPENROUTER_API_KEY"):
    print("Using OpenRouter for embeddings...")
    embeddings = OpenAIEmbeddings(
        model=os.getenv("EMBEDDING_MODEL", "openai/text-embedding-3-small"),
        openai_api_key=os.getenv("OPENROUTER_API_KEY"),
        openai_api_base="https://openrouter.ai/api/v1"
    )
else:
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

persist_directory = "./chroma_db"

# Clear existing database if it exists to avoid dimension mismatches
if os.path.exists(persist_directory):
    print(f"Clearing existing database at {persist_directory}...")
    shutil.rmtree(persist_directory)

vector_store = Chroma.from_documents(
    documents=texts,
    embedding=embeddings,
    persist_directory=persist_directory
)

print(f"Ingestion complete! Database saved to '{persist_directory}'")
