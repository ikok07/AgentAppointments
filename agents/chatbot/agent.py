import os
import sqlite3

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.constants import END, START
from langgraph.graph import StateGraph, MessagesState
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from agents.chatbot.nodes.chat import chat_node
from agents.chatbot.nodes.tools import chatbot_tools
from agents.chatbot.state import ChatbotState

conn = sqlite3.connect(os.getenv("SQLITE_FILENAME"), check_same_thread=False)
checkpointer = SqliteSaver(conn)

def get_chatbot_agent():
    graph: CompiledStateGraph[ChatbotState] = (
        (StateGraph(ChatbotState))
        .add_node("chat", chat_node)
        .add_node("tools", ToolNode(tools=chatbot_tools))
        .add_edge(START, "chat")
        .add_edge("tools", "chat")
        .add_conditional_edges("chat", tools_condition, {"tools": "tools", END: END})
        .compile(checkpointer=checkpointer)
    )
    return graph



