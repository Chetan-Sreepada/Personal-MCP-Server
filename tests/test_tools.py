import pytest

TOOLS = {
    "get_current_datetime", "calculate", "save_note", "read_notes",
    "list_notes", "delete_note", "get_weather", "search_web",
}


def test_exposes_exactly_eight_tools(client_do):
    listed = client_do(lambda c: c.list_tools())
    assert {t.name for t in listed.tools} == TOOLS


def test_datetime_with_timezone(call):
    result = call("get_current_datetime", {"timezone": "Asia/Kolkata"})
    assert not result.is_error
    assert result.structured_content["utc_offset"] == "+0530"


def test_datetime_local(call):
    assert not call("get_current_datetime").is_error


@pytest.mark.parametrize("zone", ["Mars/Base", "../etc/passwd"])
def test_datetime_bad_timezone(call, zone):
    assert call("get_current_datetime", {"timezone": zone}).is_error


@pytest.mark.parametrize("expression, expected", [
    ("(2+3)*4", 20), ("10/4", 2.5), ("-2**3", -8), ("7//2", 3), ("7%3", 1), ("+5", 5),
])
def test_calculate(call, expression, expected):
    result = call("calculate", {"expression": expression})
    assert not result.is_error
    assert result.structured_content["result"] == expected


@pytest.mark.parametrize("expression", [
    "", "1" * 201, "1/0", "2+", "__import__('os')", "abs(1)", "True+1",
    "2**101", "1e999", "(-8)**(1/3)",
])
def test_calculate_rejects(call, expression):
    assert call("calculate", {"expression": expression}).is_error


def test_note_lifecycle(call):
    saved = call("save_note", {"title": " Shopping ", "content": "Milk"})
    note_id = saved.structured_content["id"]
    assert saved.structured_content["title"] == "Shopping"
    assert call("list_notes").structured_content["count"] == 1
    assert call("read_notes", {"query": "MILK"}).structured_content["count"] == 1
    assert call("read_notes", {"query": "bread"}).structured_content["count"] == 0
    assert not call("delete_note", {"note_id": note_id}).is_error
    assert call("delete_note", {"note_id": note_id}).is_error
    assert call("list_notes").structured_content["count"] == 0


@pytest.mark.parametrize("title, content", [
    (" ", "x"), ("x", " "), ("x" * 101, "y"), ("x", "y" * 5001),
])
def test_save_note_validation(call, title, content):
    assert call("save_note", {"title": title, "content": content}).is_error


@pytest.mark.parametrize("bad", ["{not json", '{"a": 1}'])
@pytest.mark.parametrize("name, args", [
    ("list_notes", {}), ("read_notes", {}),
    ("save_note", {"title": "t", "content": "c"}),
    ("delete_note", {"note_id": "abc"}),
])
def test_bad_notes_file_is_reported_not_overwritten(call, tmp_path, bad, name, args):
    path = tmp_path / "notes.json"
    path.write_text(bad, encoding="utf-8")
    assert call(name, args).is_error
    assert path.read_text(encoding="utf-8") == bad


def test_resources_and_prompts(call, client_do):
    note_id = call("save_note", {"title": "R", "content": "body"}).structured_content["id"]
    for uri in ("notes://all", f"notes://{note_id}"):
        text = client_do(lambda c: c.read_resource(uri)).contents[0].text
        assert "body" in text
    with pytest.raises(Exception):
        client_do(lambda c: c.read_resource("notes://missing"))
    prompts = client_do(lambda c: c.list_prompts())
    assert {p.name for p in prompts.prompts} == {"summarize_notes", "research_topic"}
    topic = client_do(lambda c: c.get_prompt("research_topic", {"topic": "MCP"}))
    assert "MCP" in topic.messages[0].content.text
    assert client_do(lambda c: c.get_prompt("summarize_notes")).messages