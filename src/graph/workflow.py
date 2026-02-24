from graph.nodes import should_continue, route_tool, call_agent, check_approval_node, end_structured_output_node
from langgraph.graph import StateGraph, START, END
from state import AgentState
from langgraph.prebuilt import ToolNode
from model.load import load_model
from mcp_client.client import get_streamable_http_mcp_client
from functools import partial

mcp_client = get_streamable_http_mcp_client()
llm = load_model()

async def build_workflow() -> StateGraph:
    tools = await mcp_client.get_tools()
    tool_node = ToolNode(tools, handle_tool_errors=True)
    llm_with_tools = llm.bind_tools(tools)

    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("agent", partial(call_agent, llm=llm_with_tools))
    workflow.add_node("tools", tool_node)
    workflow.add_node("check_approval", check_approval_node)
    workflow.add_node("end_structured_output", end_structured_output_node)
    
    # Add edges
    workflow.add_edge(START, "agent")
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "check_approval": "check_approval",
            "end_structured_output": "end_structured_output"
        }
    )
    workflow.add_conditional_edges("check_approval", route_tool, {
        "tools": "tools",
        "agent": "agent"
    })
    workflow.add_edge("tools", "agent")
    workflow.add_edge("end_structured_output", END)
    return workflow
