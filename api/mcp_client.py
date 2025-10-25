from typing import Optional
from contextlib import AsyncExitStack
import traceback

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from datetime import datetime
from utils.logger import logger
import json
import os

from anthropic import Anthropic
from anthropic.types import Message


class MCPClient:
    def __init__(self) -> None:
        # Initialize session and client objects
        self.session: Optional[ClientSession] = None
        self.exit_stack = AsyncExitStack()
        self.llm = Anthropic()
        self.tools = []
        self.messages = []
        self.logger = logger

    # call a mcp tool
    async def call_tool(self, tool_name:str, tool_args:dict):
        """Call a tool with the given name and arguments"""

        try:
            result = await self.session.call_tool(tool_name, tool_args)
            return result
        except Exception as e:
            self.logger.error(f"Failed to call tool: {str(e)}")
            raise Exception(f"Failed to call tool: {str(e)}")

    # connect to MCP server
    async def connect_to_server(self, server_script_path:str):
        """Connect to an MCP server

        Args:
            server_script_path: Path to the server script (.py or .js)
        """
        try:
            # Validate file exists
            if not os.path.exists(server_script_path):
                raise ValueError(f"Server script not found: {server_script_path}")

            is_python = server_script_path.endswith(".py")
            is_js = server_script_path.endswith(".js")

            if not (is_python or is_js):
                raise ValueError("Server script must be a .py or .js file")
            
            command = "python" if is_python else "node"

            self.logger.info(f"Starting MCP server: {command} {server_script_path}")

            server_params = StdioServerParameters(
                command=command, 
                args=[server_script_path], 
                env=None
            )
            
            # Connect to server
            self.logger.info("Creating stdio client...")
            stdio_transport = await self.exit_stack.enter_async_context(stdio_client(server_params))
            self.stdio, self.write = stdio_transport

            self.logger.info("Creating client session...")
            self.session = await self.exit_stack.enter_async_context(ClientSession(self.stdio, self.write))

            # Initialize session with timeout
            self.logger.info("Initializing session...")
            await self.session.initialize()

            self.logger.info("Connected to MCP server")

            # Get available tools
            mcp_tools = await self.get_mcp_tools()
            self.tools = [
                {
                    "name":tool.name,
                    "description":tool.description,
                    "input_schema":tool.inputSchema
                }
                for tool in mcp_tools
            ]
            
            self.logger.info(f"Available tools: {[tool['name'] for tool in self.tools]}")
            
            return True
                
        except Exception as e:
            self.logger.error(f"Failed to connect to MCP server: {str(e)}")
            self.logger.debug(f"Connection error details: {traceback.format_exc()}")
            raise Exception(f"Failed to connect to MCP server: {str(e)}")

    # get mcp tool list
    async def get_mcp_tools(self):
        """Get list of tools from MCP server"""
        try:
            self.logger.info("Requesting MCP tools from the server.")
            response = await self.session.list_tools()
            tools = response.tools
            return tools
        except Exception as e:
            self.logger.error(f"Failed to get MCP tools: {str(e)}")
            self.logger.debug(f"Error details: {traceback.format_exc()}")
            raise Exception(f"Failed to get tools: {str(e)}")

    # call llm
    async def call_llm(self) -> Message:
        """Call the LLM with the given query"""
        try:
            self.logger.info("Calling LLM")
            return self.llm.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=1000,
                messages=self.messages,
                tools=self.tools,
            )
        except Exception as e:
            self.logger.error(f"Failed to call LLM: {str(e)}")
            raise Exception(f"Failed to call LLM: {str(e)}")

    # process query
    async def process_query(self,query:str):
        """Process a query using Claude and available tools, returning all messages at the end"""
        try:
            self.logger.info(f"Processing new query: {query[:1000]}...") # Log first 100 chars of query

            # Add the initial user message
            user_message = {"role":"user","content":query}
            self.messages.append(user_message)
            await self.log_conversation(self.messages)
            messages = [user_message]

            while True:
                self.logger.debug("Calling Claude API")
                response = await self.call_llm()

                # If it's a simple text response
                if response.content[0].type == "text" and len(response.content)==1:
                    assistant_message = {
                        "role":"assistant",
                        "content":response.content[0].text,
                    }
                    self.messages.append(assistant_message)
                    await self.log_conversation(self.messages)
                    messages.append(assistant_message)
                    break

                # For more complex responses with tool calls
                assistant_message = {
                    "role":"assistant",
                    "content":response.to_dict()["content"],
                }
                self.messages.append(assistant_message)
                await self.log_conversation(self.messages)
                messages.append(assistant_message)

                for content in response.content:
                    if content.type == "text":
                        # Text content within a complex response
                        text_message = {"role": "assistant", "content": content.text}
                        await self.log_conversation(self.messages)
                        messages.append(text_message)
                    elif content.type == 'tool_use':
                        tool_name = content.name
                        tool_args = content.input
                        tool_use_id = content.id

                        self.logger.info(f"Calling tool {tool_name} with args {tool_args}")

                        try:
                            # turn this one return a simple string
                            result = await self.session.call_tool(tool_name, tool_args)
                            self.logger.info(f"Tool {tool_name} result: {result}...")

                            # result = test_tool_result_content
                            tool_result_message = {
                                "role": "user",
                                "content": [
                                    {
                                        "type": "tool_result",
                                        "tool_use_id": tool_use_id,
                                        "content": result.content,
                                    }
                                ],
                            }
                            self.messages.append(tool_result_message)
                            await self.log_conversation(self.messages)
                            messages.append(tool_result_message)
                        except Exception as e:
                            error_msg = f"Tool execution failed: {str(e)}"
                            self.logger.error(error_msg)
                            raise Exception(error_msg)

            return messages
                
        except Exception as e:
            self.logger.error(f"Error processing query: {str(e)}")
            self.logger.debug(f"Query processing error details: {traceback.format_exc()}")
            raise

    # log conversation
    async def log_conversation(self, conversation:list):
        """Log the conversation to json file"""
        # Create conversations directory if it doesn't exist
        os.makedirs("conversations",exist_ok=True)

        # Convert conversation to JSON-serializable format
        serializable_conversation=[]

        for message in conversation:
            try:
                serializable_message = {
                    "role":message["role"],
                    "content":[]
                }

                # Handle both string and list content
                if isinstance(message["content"], str):
                    serializable_message["content"] = message["content"]
                elif isinstance(message["content"], list):
                    for content_item in message["content"]:
                        if hasattr(content_item, "to_dict"):
                            serializable_message["content"].append(
                                content_item.to_dict()
                            )
                        elif hasattr(content_item, "dict"):
                            serializable_message["content"].append(content_item.dict())
                        elif hasattr(content_item, "model_dump"):
                            serializable_message["content"].append(
                                content_item.model_dump()
                            )
                        else:
                            serializable_message["content"].append(content_item)

                serializable_conversation.append(serializable_message)
            except Exception as e:
                self.logger.error(f"Error processing message: {str(e)}")
                self.logger.debug(f"Message content: {message}")
                raise
        
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filepath = os.path.join("conversations",f"conversation_{timestamp}.json")

        try:
            with open(filepath, "w") as f:
                json.dump(serializable_conversation, f, indent=2, default=str)
        except Exception as e:
            self.logger.error(f"Error writing conversation to file: {str(e)}")
            self.logger.debug(f"Serializable conversation: {serializable_conversation}")
            raise
    
    # cleanup
    async def cleanup(self):
        """Cleanup resources"""
        try:
            self.logger.info("Cleaning up resources")
            await self.exit_stack.aclose()
        except Exception as e:
            self.logger.error(f"Error during cleanup: {str(e)}")