"""Tests for AgentMemoryToolset. No network: TestModel only."""

from pydantic_ai import Agent
from pydantic_ai.models.test import TestModel

from pydantic_ai_agent_memory_mini import AgentMemoryToolset


def _toolset(tmp_path):
    return AgentMemoryToolset(store=tmp_path / "memory.jsonl")


def test_remember_recall_roundtrip(tmp_path):
    toolset = _toolset(tmp_path)
    remember = toolset.tools["agent_memory_remember"].function
    recall = toolset.tools["agent_memory_recall"].function

    saved = remember("Deploys happen on Fridays", tags=["ops"])
    assert "Saved note" in saved
    assert "Deploys happen on Fridays" in recall("when are deploys")
    assert "[tags: ops]" in recall("deploys")


def test_recall_no_match(tmp_path):
    recall = _toolset(tmp_path).tools["agent_memory_recall"].function
    assert recall("nothing saved yet") == "No matching notes in memory."


def test_remember_empty_text(tmp_path):
    remember = _toolset(tmp_path).tools["agent_memory_remember"].function
    assert remember("   ").startswith("Could not save note")


def test_agent_with_toolset(tmp_path):
    agent = Agent(TestModel(), toolsets=[_toolset(tmp_path)])
    result = agent.run_sync("hello")
    assert "agent_memory_remember" in result.output
    assert (tmp_path / "memory.jsonl").exists()
