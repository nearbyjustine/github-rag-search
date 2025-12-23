
import os
import argparse
from dotenv import load_dotenv
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

# load env
load_dotenv()
openai_api_key = os.getenv("OPENAI_API_KEY")
openrouter_api_key = os.getenv("OPENROUTER_API_KEY")

print(openai_api_key)
print(openrouter_api_key)

parser = argparse.ArgumentParser(description="Query the index code.")
parser.add_argument("query", help="The question you want to ask about the code.")
args = parser.parse_args()

if not openai_api_key and not openrouter_api_key:
    print("Error: neither OPENAI_API_KEY nor OPENROUTER_API_KEY environment variable is set.")
    exit(1)

persist_directory = "./chroma_db"

if not os.path.exists(persist_directory):
    print(f"Error: Database not found at '{persist_directory}'. Please run ingest.py first.")
    exit(1)

print("Loading database...")
if openrouter_api_key:
    embeddings = OpenAIEmbeddings(
        model=os.getenv("EMBEDDING_MODEL", "openai/text-embedding-3-small"),
        openai_api_key=openrouter_api_key,
        openai_api_base="https://openrouter.ai/api/v1"
    )
else:
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

vector_store = Chroma(
    persist_directory=persist_directory,
    embedding_function=embeddings
)

print(f"Searching for: '{args.query}'")
retriever = vector_store.as_retriever(search_kwargs={"k": 4})

print("Generating answer...")
if openrouter_api_key:
    model_name = os.getenv("LLM_MODEL", "openai/gpt-oss-120b:free")
    print(f"Using OpenRouter ({model_name})...")
    llm = ChatOpenAI(
        model_name=model_name,
        temperature=0,
        openai_api_key=openrouter_api_key,
        openai_api_base="https://openrouter.ai/api/v1"
    )
else:
    llm = ChatOpenAI(model_name="gpt-4o", temperature=0)

template = """Answer the question based only on the following context:
{context}

Question: {question}
"""
prompt = ChatPromptTemplate.from_template(template)

def format_docs(docs):
    return "\n\n".join([d.page_content for d in docs])

chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)

result = chain.invoke(args.query)
print("\n=== Answer ===\n")
print(result)

# Manually fetch docs for sources display
print("\n=== Sources ===\n")
relevant_docs = retriever.invoke(args.query)
for doc in relevant_docs:
    source = doc.metadata.get('source', 'Unknown')
    print(f"- {source}")
