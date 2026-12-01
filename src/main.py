
from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict
from langchain_core.prompts import ChatPromptTemplate
import asyncio
from config import config
from memory.rag import retrieval
from orc import tool_category
from mcp_tools import load_tools

main_model = config.primary_llm
secondary_model = config.secondary_llm

mcp_tools = []
tool_map = {}


class State(TypedDict):
    user_question: str
    context: str
    model_answer: str
    orc_category: str


def guardrails_inp():
    pass


def retrieval_node(state: State) -> dict:
    return {"context": retrieval(state["user_question"])}


def orchastrator_node(state: State) -> dict:
    category = tool_category(state["user_question"])
    return {"orc_category": category}


def orc_router(state: State) -> dict:
    if state["orc_category"] == "tool":
        return "tool"
    return "chat"


async def tools_node(state: State) -> dict:

    llm = secondary_model.bind_tools(mcp_tools)
    ai_msg = await llm.ainvoke(state["user_question"])

    results = []
    for call in ai_msg.tool_calls:
        out = await tool_map[call["name"]].ainvoke(call["args"])
        results.append(f"[{call['name']}]\n{out}")

    return {"context": "\n\n".join(results)}


def chat_node(state: State) -> dict:

    prompt = ChatPromptTemplate.from_messages([
        ("system",
         "You are a chatbot specialised in the 'Attention Is All You Need' paper, "
         "which has been ingested into your knowledge through RAG. "
         "You can also answer general questions and chit-chat like a normal assistant.\n\n"
         "Rules:\n"
         "- If the question is about the paper, answer from the CONTEXT below and cite the page.\n"
         "- If the context is empty or irrelevant, do not invent paper details; "
         "say the paper doesn't cover it, or answer normally if it's a general question.\n\n"
         "CONTEXT:\n{context}"),
        ("human", "{query}"),
    ])

    messages = prompt.invoke(
        {"query": state["user_question"],
         "context": state.get("context", "")}).to_messages()

    answer = secondary_model.invoke(messages).content
    return {"model_answer": answer}


builder = StateGraph(State)
builder.add_node("orch", orchastrator_node)
builder.add_node("retrieve", retrieval_node)
builder.add_node("chat", chat_node)
builder.add_node("tool", tools_node)


builder.add_edge(START, "orch")
builder.add_conditional_edges(
    "orch", orc_router, {"tool": "tool", "chat": "retrieve"})
builder.add_edge("tool", "chat")
builder.add_edge("retrieve", "chat")
builder.add_edge("chat", END)

graph = builder.compile()


async def setup():
    global mcp_tools, tool_map
    mcp_tools = await load_tools()
    tool_map = {t.name: t for t in mcp_tools}


async def main():
    global mcp_tools, tool_map
    mcp_tools = await load_tools()
    tool_map = {t.name: t for t in mcp_tools}

    while True:
        userinpt = input("You: ")
        if userinpt.strip().lower() in {"exit", "quit"}:
            break
        if userinpt:
            result = await graph.ainvoke({"user_question": userinpt})
            print("Bot:", result["model_answer"])


if __name__ == "__main__":
    asyncio.run(main())
