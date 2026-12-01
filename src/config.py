from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os
from dataclasses import dataclass, field
from langchain_openrouter import ChatOpenRouter
from langchain_community.embeddings import JinaEmbeddings
from typesafe_sdk import Choice, TypeSafeClient
load_dotenv()


@dataclass
class AppConfig:
    primary_llm: ChatGroq = field(default_factory=lambda: ChatGroq(
        model="openai/gpt-oss-120b",
        api_key=os.getenv("GROQ_API_KEY_2", ""),
        temperature=0.7,
        max_tokens=2048,
    ))

    secondary_llm: ChatGroq = field(default_factory=lambda: ChatGroq(
        model="openai/gpt-oss-20b",
        api_key=os.getenv("GROQ_API_KEY_3", ""),
        temperature=0.3,
        max_tokens=2048,
    ))

    jevmodel: TypeSafeClient = field(default_factory=lambda: TypeSafeClient(
        api_key=os.getenv("OPENROUTER_API_KEY1", ""),
        base_url="https://openrouter.ai/api",
        model="typesafe/jev-1.13",

    ))
    embedding_model: JinaEmbeddings = field(default_factory=lambda: JinaEmbeddings(
        jina_api_key=os.getenv("JINA_API_KEY", ""),
        model_name="jina-embeddings-v4",

    ))


config = AppConfig()
