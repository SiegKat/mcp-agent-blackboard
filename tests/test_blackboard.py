import time

from mcp_research_collective.blackboard import Belief, Blackboard


def test_upsert_overwrites_same_key():
    bb = Blackboard()
    bb.upsert("k", "v1", source="a")
    bb.upsert("k", "v2", source="b")
    b = bb.read("k")
    assert b is not None
    assert b.value == "v2"
    assert b.source == "b"


def test_read_returns_none_for_missing_key():
    assert Blackboard().read("nope") is None


def test_belief_expires_after_ttl():
    bb = Blackboard()
    bb.upsert("short", "value", source="x", ttl=0.05)
    time.sleep(0.1)
    assert bb.read("short") is None


def test_query_by_regex_pattern_on_key():
    bb = Blackboard()
    bb.upsert("alpha.one", 1, source="x")
    bb.upsert("alpha.two", 2, source="x")
    bb.upsert("beta.one", 3, source="x")
    matches = bb.query(r"^alpha\.")
    assert {b.key for b in matches} == {"alpha.one", "alpha.two"}


def test_query_by_regex_pattern_on_string_value():
    bb = Blackboard()
    bb.upsert("k1", "the quick brown fox", source="x")
    bb.upsert("k2", "lazy dogs sleep", source="x")
    matches = bb.query("brown")
    assert [b.key for b in matches] == ["k1"]


def test_query_by_tag():
    bb = Blackboard()
    bb.upsert("a", 1, source="x", tags=["draft"])
    bb.upsert("b", 2, source="x", tags=["final"])
    bb.upsert("c", 3, source="x", tags=["draft", "review"])
    drafts = bb.query(tag="draft")
    assert {b.key for b in drafts} == {"a", "c"}


def test_query_combines_pattern_and_tag():
    bb = Blackboard()
    bb.upsert("x.one", 1, source="s", tags=["important"])
    bb.upsert("y.one", 2, source="s", tags=["important"])
    bb.upsert("x.two", 3, source="s", tags=["nope"])
    matches = bb.query(r"^x\.", tag="important")
    assert [b.key for b in matches] == ["x.one"]


def test_query_skips_expired_beliefs():
    bb = Blackboard()
    bb.upsert("short", "v", source="x", ttl=0.01, tags=["t"])
    bb.upsert("long", "v", source="x", tags=["t"])
    time.sleep(0.05)
    matches = bb.query(tag="t")
    assert [b.key for b in matches] == ["long"]


def test_dump_excludes_expired():
    bb = Blackboard()
    bb.upsert("short", "v", source="x", ttl=0.01)
    bb.upsert("long", "v", source="x")
    time.sleep(0.05)
    assert set(bb.dump().keys()) == {"long"}


def test_belief_dataclass_records_provenance_and_confidence():
    b = Belief(
        key="k", value="v", source="agent-1",
        confidence=0.9, tags=["t1"], provenance={"step": 3},
    )
    assert b.confidence == 0.9
    assert b.tags == ["t1"]
    assert b.provenance == {"step": 3}
    assert b.expired() is False


def test_clear_empties_store():
    bb = Blackboard()
    bb.upsert("a", 1, source="x")
    bb.upsert("b", 2, source="x")
    bb.clear()
    assert bb.dump() == {}
