from config import config
from dataclasses import dataclass, field
from typesafe_sdk import Choice, TypeSafeClient
jev_client = config.jevmodel


@dataclass
class ToolRoute:
    category: str
    score: float
    tools: list


def tool_category(question):
    response = jev_client.system_one(

        state={"question": question},
        questions={
            "category": Choice(
                instructions="Decide if the user query needs a TOOL (live/recent info) or just CHAT.",
                criteria={
                    "tool": "Real-time or recent info: current office holders, news, sports results, stocks, prices, anything new.",
                    "chat_only": "Greetings, casual talk, advice, emotional support, opinions, or timeless general knowledge.",
                },
            ),
        },
    )
    return response.answers["category"].choice



