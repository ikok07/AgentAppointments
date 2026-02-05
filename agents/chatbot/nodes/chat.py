import os

from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.types import Command

from agents.chatbot.nodes.tools import chatbot_tools
from agents.chatbot.prompts.main_prompt import MAIN_CHATBOT_PROMPT
from agents.chatbot.state import ChatbotState

llm = ChatOpenAI(
    model=os.getenv("CHATBOT_MODEL")
)

llm_with_tools = llm.bind_tools(tools=chatbot_tools)

def chat_node(state: ChatbotState):
    print(f"Provided variables:\nuser={state["user"]}")
    return Command(update={
        "messages": [
            llm_with_tools.invoke(
                [
                    SystemMessage(content=f"{MAIN_CHATBOT_PROMPT}\nProvided variables:\nuser={state["user"]}")
                ] + state["messages"]
            )
        ]
    })