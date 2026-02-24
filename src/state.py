from pydantic import BaseModel, Field
from typing import Annotated, List, Dict, Any, Optional
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

import operator


class AgentState(BaseModel):
    messages: Annotated[List[BaseMessage], operator.add]
    findings: Optional[dict[Any, Any]] = None
    llm_calls: Annotated[int, operator.add] = Field(default=0)
    is_tool_approved: Optional[bool] = None