
from bedrock_agentcore import BedrockAgentCoreApp
from graph.workflow import build_workflow
from utils import is_tool_approval_message
from invoke import graph_trigger_handler
from memory import get_checkpointer

import logging
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Integrate with Bedrock AgentCore
app = BedrockAgentCoreApp()

graph = None


@app.entrypoint
async def invoke(payload):
    global graph
    if graph is None:
        workflow = await build_workflow()
        graph = workflow.compile(checkpointer=get_checkpointer())
    
    graph_response =  await graph_trigger_handler(graph, payload)
    structured_findings = graph_response.get("findings")
    if structured_findings:
        structured_findings = json.dumps(structured_findings)
    return {
        "result": graph_response["messages"][-1].content,
        "structured_response": structured_findings,
        "llm_calls": graph_response["llm_calls"],
        "tool_calls": graph_response["messages"][-1].tool_calls if hasattr(graph_response["messages"][-1], "tool_calls") else []
    }

if __name__ == "__main__":
    app.run()