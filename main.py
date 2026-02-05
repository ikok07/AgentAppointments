from dotenv import load_dotenv
load_dotenv()

from utils.checkpointer import reset_chat_history

from models.user import SafeUser

from utils.users import parse_credentials

from langchain_core.messages import HumanMessage, BaseMessage

from agents.chatbot.agent import get_chatbot_agent
from agents.chatbot.state import ChatbotState

def main():
    email = input("Enter email:")
    password = input("Enter password:")

    user = parse_credentials(email, password)
    if not user:
        print("Invalid credentials or missing user!")
        exit(1)

    prompt = input("Enter agent prompt ('q' - exit, 'r' - reset chat):")

    while prompt != "q":
        match prompt:
            case 'r':
                reset_chat_history(thread_id=user.id)
                print("Chat history deleted!")
            case _:
                result = (
                    get_chatbot_agent()
                    .invoke(
                        ChatbotState(user=SafeUser.model_validate(user), messages=[HumanMessage(prompt)]),
                        config={"configurable": {"thread_id": user.id}}
                    )
                )

                message: BaseMessage = result["messages"][-1]
                print(message.content)
        prompt = input("Enter agent prompt or 'q' for exit:")

if __name__ == "__main__":
    main()