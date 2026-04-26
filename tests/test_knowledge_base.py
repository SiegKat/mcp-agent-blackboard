from mcp_research_collective.knowledge_base import load_kb


def test_load_kb_finds_faculty_senate_topic():
    kb = load_kb()
    assert "faculty_senate.definition" in kb


def test_topic_has_what_why_how_lists():
    kb = load_kb()
    topic = kb["faculty_senate.definition"]
    for section in ("what", "why", "how"):
        assert isinstance(topic[section], list)
        assert len(topic[section]) >= 1
