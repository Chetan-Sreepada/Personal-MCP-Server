from mcp.server import MCPServer


def summarize_notes() -> str:
    """Summarize all saved notes."""
    return (
        "Use the read_notes tool to get my notes. "
        "Summarize them in bullet points and list any action items."
    )


def research_topic(topic: str) -> str:
    """Research a topic and save the findings."""
    return (
        f"Use search_web to research: {topic}. "
        "Summarize the findings with source links, "
        "then save the summary using save_note."
    )


def register(mcp: MCPServer) -> None:
    mcp.prompt()(summarize_notes)
    mcp.prompt()(research_topic)