from src.core.llm.stub_client import StubClient
from src.features.sql_agent.agent_logic import SqlAgent


async def test_happy_path():
    agent = SqlAgent(llm=StubClient(sql_responses=["SELECT Name FROM artists ORDER BY ArtistId LIMIT 3"]))
    res = await agent.run("ilk sanatçıları göster")
    assert res.error is None
    assert res.columns == ["Name"]
    assert len(res.rows) == 3
    assert res.summary  # stub summary text
    assert res.attempts == 0


async def test_self_correction_recovers():
    agent = SqlAgent(
        llm=StubClient(
            sql_responses=[
                "SELECT * FROM not_a_table",            # exec fails
                "SELECT Name FROM artists LIMIT 2",     # corrected
            ]
        )
    )
    res = await agent.run("sanatçılar")
    assert res.error is None
    assert res.attempts == 1
    assert len(res.rows) == 2


async def test_guardrail_blocks_and_gives_up():
    agent = SqlAgent(llm=StubClient(sql_responses=["DROP TABLE artists"]))
    res = await agent.run("delete everything")
    assert res.rows == []
    assert "could not be run" in res.summary


async def test_stream_emits_expected_events():
    agent = SqlAgent(llm=StubClient(sql_responses=["SELECT Name FROM artists LIMIT 1"]))
    types = [ev["type"] async for ev in agent.stream("sanatçı")]
    assert "sql_generated" in types
    assert "executing" in types
    assert "result" in types
    assert "summary" in types
    assert types[-1] == "done"
