# first-agent

A small multi-agent research assistant built with the [Claude Agent SDK](https://docs.claude.com/en/docs/agent-sdk/overview).

You ask a question. A coordinator agent splits it into two subtopics, sends each one to a **researcher** subagent that searches the web, has a **reviewer** subagent check the findings for gaps and weak claims, and then writes a short answer with sources. Each hand-off is printed as it happens:

```
[coordinator] → researcher: History of solid-state batteries
[researcher] WebSearch solid-state battery breakthroughs
[researcher] ✓ done, back to coordinator
[coordinator] → reviewer: Check findings for gaps
```

## Run it

Requires Python 3.13+, [uv](https://docs.astral.sh/uv/) and an Anthropic API key.

```bash
export ANTHROPIC_API_KEY=sk-ant-...
uv run first-agent
```

The agents are defined in `src/first_agent/__init__.py`.
