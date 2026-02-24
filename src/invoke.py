from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.types import Command
from langgraph.graph.state import CompiledStateGraph
from instructions import prompts
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def graph_trigger_handler(graph: CompiledStateGraph, payload):
    prompt = payload.get("prompt", prompts.DEFAULT_PROMPT)
    thread_id = payload.get("thread_id", "default_session")
    actor_id = payload.get("actor_id", "default_actor")
    user_tool_approval = payload.get("approved")
    config = {"configurable": {"thread_id": thread_id, "actor_id": actor_id}}

    # snapshot = graph.get_state(config=config)
    
    if user_tool_approval is None and prompt:
        # Simple start situation
        logger.info(prompt)
        logger.info(prompts.SYSTEM_INSTRUCTIONS)
        return await graph.ainvoke({
            "messages": [
                SystemMessage(content=prompts.SYSTEM_INSTRUCTIONS),
                HumanMessage(content=prompt)
            ]
        }, config=config)
    elif user_tool_approval is not None:
        # This is a tool approval situation
        return await graph.ainvoke(
            Command(resume=user_tool_approval),
            config=config
        )
    else:
        raise ValueError("Received graph trigger without prompt or approval decision")
