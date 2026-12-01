# Jina Embeddings
from flashrank import Ranker
from langchain_chroma import Chroma
from langchain_community.document_compressors import FlashrankRerank
from langchain_classic.retrievers import ContextualCompressionRetriever
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from memory.ingest import vectorstore
from config import config


# Retrieval
def retrieval(query: str):

    retriever = vectorstore.as_retriever(kwargs=20)
    ranker = Ranker(model_name="ms-marco-MiniLM-L-12-v2")
    reranker = FlashrankRerank(client=ranker, top_n=5)

    retriever = ContextualCompressionRetriever(
        base_compressor=reranker,
        base_retriever=retriever
    )
    print("used rag")
    docs = retriever.invoke(query)
    for d in docs:
        reply = d.page_content[:200], "\n---"
    return reply
