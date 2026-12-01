
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from config import config


# Load docs
loader = PyPDFLoader("atsa.pdf")

document = loader.load()

# Chunk docs


splitter = RecursiveCharacterTextSplitter(
    separators=["\n\n", "\n", ". ", " ", ""],
    chunk_size=512,
    chunk_overlap=50,
    length_function=len,
    is_separator_regex=False
)

chunks = splitter.split_documents(document)

# Vector store

vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=config.embedding_model,
    persist_directory="chroma_db"
)
