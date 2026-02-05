from langgraph.graph import MessagesState

from models.user import SafeUser


class ChatbotState(MessagesState):
    user: SafeUser