import pytest
from backend.agent.tools import ToolRegistry
from backend.agent.orchestrator import AgentOrchestrator
from backend.data.seed_db import seed_database

@pytest.fixture(autouse=True)
def setup_db():
    seed_database()

def test_tool_registry_skill_extraction():
    tools = ToolRegistry()
    res = tools.execute_tool("extract_skills_from_text", {
        "text": "Experienced engineer with 4 years in Python, FastAPI, Docker, and PostgreSQL building microservices."
    })
    assert "python" in res["extracted_skills"]
    assert "fastapi" in res["extracted_skills"]
    assert "docker" in res["extracted_skills"]
    assert res["estimated_years_experience"] == 4

def test_agent_orchestrator_job_search():
    agent = AgentOrchestrator(candidate_id="cand-01")
    resp = agent.process_message(None, "Search for remote senior AI engineer jobs")
    assert resp.session_id is not None
    assert len(resp.tool_calls) > 0
    assert resp.tool_calls[0].name == "search_jobs"
    assert "Cognita AI" in resp.reply or "Engineer" in resp.reply

def test_agent_match_evaluation():
    agent = AgentOrchestrator(candidate_id="cand-01")
    resp = agent.process_message(None, "Calculate match score for job-ai-01")
    assert any(t.name == "match_candidate_to_job" for t in resp.tool_calls)
    assert "Match Analysis" in resp.reply
