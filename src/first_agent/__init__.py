import asyncio

from claude_agent_sdk import (
    AgentDefinition,
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    ServerToolUseBlock,
    ToolResultBlock,
    ToolUseBlock,
    UserMessage,
    query,
)

options = ClaudeAgentOptions(
    system_prompt=(
        "You coordinate research. Split the question into 2 subtopics, "
        "send each to the researcher, then have the reviewer check the "
        "findings. Write a short final answer with sources."
    ),
    allowed_tools=["Agent", "WebSearch"],
    agents={
        "researcher": AgentDefinition(
            description="Researches one subtopic on the web.",
            prompt="Return 3 key findings, each with a source URL.",
            tools=["WebSearch"],
        ),
        "reviewer": AgentDefinition(
            description="Checks findings for gaps and weak claims.",
            prompt="List unsupported claims, conflicts and gaps.",
            tools=["WebSearch"],
        ),
    },
    max_turns=15,
)

# Tool names the SDK uses for spawning a subagent (newer: "Agent", older: "Task").
SPAWN_TOOLS = {"Agent", "Task"}


def log(text: str) -> None:
    print(f"\033[2m{text}\033[0m", flush=True)  # dimmed, so the final answer stands out


async def run(question: str) -> None:
    # Maps the tool_use id of each spawn to the subagent's name, so messages
    # tagged with that id as parent_tool_use_id can be labelled.
    spawned: dict[str, str] = {}

    async for message in query(prompt=question, options=options):
        if isinstance(message, AssistantMessage):
            who = spawned.get(message.parent_tool_use_id, "coordinator")
            for block in message.content:
                if isinstance(block, ToolUseBlock) and block.name in SPAWN_TOOLS:
                    name = block.input.get("subagent_type", "subagent")
                    spawned[block.id] = name
                    task = block.input.get("description") or block.input.get("prompt", "")
                    log(f"[{who}] → {name}: {task[:100]}")
                elif isinstance(block, (ToolUseBlock, ServerToolUseBlock)):
                    detail = block.input.get("query") or ""
                    log(f"[{who}] {block.name} {detail}".rstrip())

        elif isinstance(message, UserMessage) and isinstance(message.content, list):
            for block in message.content:
                if isinstance(block, ToolResultBlock) and block.tool_use_id in spawned:
                    status = "failed" if block.is_error else "done"
                    log(f"[{spawned[block.tool_use_id]}] ✓ {status}, back to coordinator")

        elif isinstance(message, ResultMessage):
            print()
            print(message.result or f"Stopped: {message.subtype}")


def main() -> None:
    question = input("Research question: ")
    asyncio.run(run(question))
