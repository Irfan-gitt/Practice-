from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel

from main import graph, setup
app = FastAPI()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await setup()
    yield

app = FastAPI(lifespan=lifespan)


class Ask(BaseModel):
    question: str


@app.post("/chat")
async def chat(body: Ask):

    result = await graph.ainvoke({"user_question": body.question})
    print("answer:", result["model_answer"])

    return {"answer": result["model_answer"]}


@app.get("/")
def home():
    return FileResponse("src/index.html")
