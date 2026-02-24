from langgraph.types import StateSnapshot


def is_tool_approval_message(snapshot: StateSnapshot) -> bool:
    return snapshot.next and "tools" in snapshot.next

