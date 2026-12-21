# pydantic-ai-agent-memory-mini

Created by Umesh Tharuka Malaviarachchi at Xylos Labs.

Pydantic AI toolset for
[agent-memory-mini](https://github.com/Xylos-Labs/agent-memory-mini):
local-first long-term memory for your agent, stored in a plain JSONL
file. No server, no API key, and every note stays readable from the
`agent-memory` CLI and its MCP server.

## Install

```bash
pip install pydantic-ai-agent-memory-mini
```

## Use

```python
from pydantic_ai import Agent
from pydantic_ai_agent_memory_mini import AgentMemoryToolset

agent = Agent(
    "openai:gpt-4o-mini",
    toolsets=[AgentMemoryToolset()],
    instructions="Check your long-term memory before answering.",
)

result = agent.run_sync("Remember that deploys happen on Fridays.")
print(result.output)
```

The toolset gives the agent two tools:

- `agent_memory_remember` saves a fact, decision or observation,
  with optional tags.
- `agent_memory_recall` searches saved notes by relevance.

Options: `store=` (path to the JSONL store file; defaults to the
same resolution as the CLI, including `AGENT_MEMORY_STORE`),
`session=` (default session name for saved notes), `semantic=True`
for TF-IDF semantic recall, and `graph=True` to also return
memory-graph neighbours of the matches.

## License

MIT licensed. Created by Umesh Tharuka Malaviarachchi at Xylos Labs.
