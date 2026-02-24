from langgraph.checkpoint.memory import MemorySaver
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_checkpointer():
    logger.info("Getting Memory...")
    localDev = os.environ.get("LOCAL_DEV")
    if localDev == "1":
        logger.info("Returning Memory Checkpointer")
        return MemorySaver()
    else:
        # Agent Core ShortTerm Mem
        from langgraph_checkpoint_aws import AgentCoreMemorySaver
        MEMORY_ID = "memory_optimizer_agent-smYQC7EQ4a"
        REGION = "us-east-2"
        logger.info("Returning AgentCoreMemorySaver Checkpointer")
        return AgentCoreMemorySaver(MEMORY_ID, region_name=REGION)