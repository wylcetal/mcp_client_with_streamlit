import asyncio
from utils.logger import logger
import streamlit as st
from chatbot import Chatbot

# Main function
async def main():
    if "server_connected" not in st.session_state:
        st.session_state["server_connected"] = False

    if "tools" not in st.session_state:
        st.session_state["tools"] = []

    if "messages" not in st.session_state:
        st.session_state["messages"] = []

    # API URL
    API_URL = "http://localhost:8000"

    # Set page config
    st.set_page_config(page_title="MCP Client", page_icon=":shark")

    # Initialize chatbot
    chatbot = Chatbot(API_URL)

    # Render chatbot
    await chatbot.render()

if __name__ == "__main__":
    asyncio.run(main())
