"""
Base Agent Class
Provides common functionality for all domain-specific agents.
"""

import logging
from typing import Optional, Dict, Any
from abc import ABC, abstractmethod
import json

from anthropic import Anthropic
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import ANTHROPIC_API_KEY, CLAUDE_MODEL
from orchestration.state import LoanApplicationState

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    Base class for all specialized agents in the loan approval system.
    Provides Claude API integration and MCP tool handling.
    """

    def __init__(self, agent_name: str, system_prompt: str, mcp_tools: list = None):
        """
        Initialize base agent.

        Args:
            agent_name: Name of the agent
            system_prompt: System prompt for Claude
            mcp_tools: List of MCP tool definitions
        """
        self.agent_name = agent_name
        self.system_prompt = system_prompt
        self.mcp_tools = mcp_tools or []
        self.client = Anthropic(api_key=ANTHROPIC_API_KEY)
        self.model = CLAUDE_MODEL

        logger.info(f"Initialized {agent_name} agent")

    def create_tool_use_block(self, tool_name: str, tool_input: dict) -> dict:
        """
        Create a tool use block for Claude API.

        Args:
            tool_name: Name of tool to use
            tool_input: Input parameters for tool

        Returns:
            Tool use block
        """
        return {
            "type": "tool_use",
            "id": f"tool_{tool_name}_{id(tool_input)}",
            "name": tool_name,
            "input": tool_input,
        }

    def execute_mcp_tool(self, tool_name: str, tool_input: dict) -> dict:
        """
        Execute an MCP tool directly (simulated).

        Args:
            tool_name: Name of tool
            tool_input: Tool input

        Returns:
            Tool result
        """
        # This would normally route to the actual MCP server
        # For now, we return a placeholder that Claude can work with
        logger.info(f"Executing tool {tool_name} with input: {tool_input}")

        # Placeholder - in production, this would call the actual MCP server
        return {"status": "executed", "tool": tool_name, "result": {}}

    def call_claude(
        self,
        user_message: str,
        tools: Optional[list] = None,
        max_tokens: int = 2048,
    ) -> Dict[str, Any]:
        """
        Call Claude API with tools support.

        Args:
            user_message: User message to send
            tools: List of tools available to Claude
            max_tokens: Maximum tokens in response

        Returns:
            Claude's response
        """
        if tools is None:
            tools = self.mcp_tools

        logger.debug(f"Calling Claude for {self.agent_name}")

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=self.system_prompt,
                tools=tools,
                messages=[{"role": "user", "content": user_message}],
            )

            # Extract text response
            result_text = ""
            tool_calls = []

            for block in response.content:
                if hasattr(block, "text"):
                    result_text = block.text
                elif block.type == "tool_use":
                    tool_calls.append(
                        {
                            "name": block.name,
                            "input": block.input,
                            "id": block.id,
                        }
                    )

            return {
                "success": True,
                "text": result_text,
                "tool_calls": tool_calls,
                "raw_response": response,
            }

        except Exception as e:
            logger.error(f"Error calling Claude: {str(e)}")
            return {"success": False, "error": str(e)}

    def parse_tool_result(self, response: dict) -> Dict[str, Any]:
        """
        Parse Claude's response and extract structured data.

        Args:
            response: Claude's response

        Returns:
            Parsed result
        """
        if not response.get("success"):
            return {"success": False, "error": response.get("error", "Unknown error")}

        result = {
            "success": True,
            "text": response.get("text", ""),
            "tools_used": [t["name"] for t in response.get("tool_calls", [])],
        }

        return result

    @abstractmethod
    def analyze(self, state: LoanApplicationState) -> Dict[str, Any]:
        """
        Analyze application based on agent's responsibility.
        Must be implemented by subclasses.

        Args:
            state: Current workflow state

        Returns:
            Analysis results to be merged into state
        """
        pass

    def get_agent_info(self) -> dict:
        """Get information about this agent."""
        return {
            "name": self.agent_name,
            "model": self.model,
            "tools": [t["name"] for t in self.mcp_tools],
        }
