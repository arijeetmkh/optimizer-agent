from typing import Literal, Annotated, List, Dict, Any
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langgraph.types import interrupt
from langgraph.config import var_child_runnable_config
from langchain_core.runnables import RunnableConfig
from state import AgentState
from model.load import load_model
from mcp_client.client import get_streamable_http_mcp_client
from model.output import OptimizationFindings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

mcp_client = get_streamable_http_mcp_client()
tools = None
llm_with_tools = None


# Agent Node
async def call_agent(state: AgentState, llm):
    messages = state.messages
    response = await llm.ainvoke(messages)
    return {
        'messages': [response],
        'llm_calls': 1,
        'is_tool_approved': None
    }


async def check_approval_node(state: AgentState, config: RunnableConfig):
    last_message = state.messages[-1]
    if not hasattr(last_message, "tool_calls") or not last_message.tool_calls:
        # No tool calls, just continue
        return { "is_tool_approved": None }
    
    # Tool call detected, wait for approval
    logger.info(f"Before interrupt...")
    decision = interrupt("Do you approve the tool calls?")
    
    logger.info(f"After interrupt... decision={decision}")
    rejection_messages = []
    if decision is False:
        tool_call = last_message.tool_calls[0]
        tool_name = tool_call['name']
        rejection_messages.append(ToolMessage(
            tool_call_id=tool_call['id'],
            tool_name=tool_name,
            content="Tool usage denied by user."
        ))

    return { 
        "is_tool_approved": decision, 
        "messages": rejection_messages
    }

async def end_structured_output_node(state: AgentState, config: RunnableConfig):
    from .workflow import llm
    structured_output_llm = llm.with_structured_output(OptimizationFindings)
    findings = await structured_output_llm.ainvoke(state.messages)
    return {
        "findings": findings.model_dump()
    }


async def route_tool(state: AgentState):
    approved = state.is_tool_approved
    if approved is True:
        return "tools"
    else:
        return "agent"


# Conditional Logic Node
async def should_continue(state: AgentState) -> Literal["tools", END]:
    messages = state.messages
    last_message = messages[-1]

    # Check if the llm has requested a tool call
    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        return "check_approval"
    else:
        return "end_structured_output"
