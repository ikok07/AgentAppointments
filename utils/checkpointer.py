import os

from langgraph.checkpoint.sqlite import SqliteSaver

def reset_chat_history(thread_id: str):
    with SqliteSaver.from_conn_string(os.getenv("SQLITE_FILENAME")) as checkpointer:
        checkpointer.delete_thread(thread_id)