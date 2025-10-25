import streamlit as st
import httpx
from typing import Dict, Any
import json


class Chatbot:
    def __init__(self, api_url: str):
        self.api_url = api_url
        self.current_tool_call = {"name": None, "args": None}
        self.messages = st.session_state["messages"]

    def display_message(self, message: Dict[str, Any]):
        """Display a message in the chat interface"""

        # Display user message (text)
        if message["role"] == "user" and type(message["content"]) == str:
            st.chat_message("user").markdown(message["content"])
            return

        # display tool result
        if message["role"] == "user" and type(message["content"]) == list:
            for content in message["content"]:
                if content.get("type") == "tool_result":
                    with st.chat_message("assistant"):
                        st.write(f"🔧 Called tool: {self.current_tool_call['name']}: ")

                        # Extract the actual text content
                        tool_content = content.get("content", [])

                        if isinstance(tool_content, list) and len(tool_content) > 0:
                            # Get the text from the first content item
                            text_content = tool_content[0].get("text", "No content")

                            # Display the tool call details
                            with st.expander("Tool Details", expanded=False):
                                st.json(
                                    {
                                        "name": self.current_tool_call["name"],
                                        "args": self.current_tool_call["args"],
                                    },
                                    expanded=False,
                                )

                            # Display the result
                            if len(text_content) > 500:
                                with st.expander(
                                    "Tool Result (click to expand)", expanded=False
                                ):
                                    st.text(text_content)
                            else:
                                st.info(text_content)
                        else:
                            st.warning("No tool result content available")
            return

        # display ai message
        if message["role"] == "assistant" and type(message["content"]) == str:
            st.chat_message("assistant").markdown(message["content"])
            return

        # store current ai tool use
        if message["role"] == "assistant" and type(message["content"]) == list:
            for content in message["content"]:
                # ai tool use
                if content.get("type") == "tool_use":
                    self.current_tool_call = {
                        "name": content.get("name"),
                        "args": content.get("input", {}),
                    }
                # AI text content in complex response
                elif content.get("type") == "text":
                    text = content.get("text", "")
                    if text.strip():
                        st.chat_message("assistant").markdown(text)

    async def get_tools(self):
        """Fetch available tools from the API"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.api_url}/tools",
                    headers={"Content-Type": "application/json"},
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            st.error(f"Error fetching tools: {str(e)}")
            return {"tools": []}

    async def render(self):
        """Render the chatbot interface"""
        st.title("🤖 MCP Client Chatbot")

        with st.sidebar:
            st.subheader("⚙️ Settings")
            st.write("API URL: ", self.api_url)

            # Fetch and display tools
            try:
                result = await self.get_tools()
                tools = result.get("tools", [])

                st.subheader("🔧 Available Tools")
                if tools:
                    for tool in tools:
                        with st.expander(f"📌 {tool['name']}", expanded=False):
                            st.write(tool.get("description", "No description"))
                else:
                    st.warning("No tools available")
            except Exception as e:
                st.error(f"Error loading tools: {str(e)}")

            # Add clear chat button
            if st.button("🗑️ Clear Chat"):
                st.session_state["messages"] = []
                st.rerun()

        # Display existing messages
        for message in self.messages:
            self.display_message(message)

        # Handle new query
        query = st.chat_input("Enter your query here...")

        if query:
            # Display user message immediately
            st.chat_message("user").markdown(query)

            # Show loading spinner
            with st.spinner("🤔 Thinking..."):
                try:
                    async with httpx.AsyncClient(timeout=60.0) as client:
                        response = await client.post(
                            f"{self.api_url}/query",
                            json={"query": query},
                            headers={"Content-Type": "application/json"},
                        )
                        if response.status_code == 200:
                            result = response.json()
                            messages = result.get("messages", [])

                            # Update session state
                            st.session_state["messages"] = messages

                            # Rerun to display new messages
                            st.rerun()
                        else:
                            st.error(
                                f"API Error: {response.status_code} - {response.text}"
                            )

                except httpx.TimeoutException:
                    st.error("⏱️ Request timed out. The query is taking too long.")
                except httpx.HTTPError as e:
                    st.error(f"🔴 HTTP Error: {str(e)}")
                except json.JSONDecodeError as e:
                    st.error(
                        f"🔴 JSON Error: {str(e)}\nResponse might be empty or malformed."
                    )
                except Exception as e:
                    st.error(f"🔴 Error processing query: {str(e)}")
                    st.exception(e)  # This will show the full traceback in the UI
