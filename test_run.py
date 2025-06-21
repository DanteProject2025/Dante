# test_run.py
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))

from core.chat_controller import ChatController

if __name__ == "__main__":
    chat = ChatController()
    response = chat.respond("What is the meaning of life?")
    print(response)