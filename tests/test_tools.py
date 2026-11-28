import database
from tools import SetPieceTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SetPieceTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_search_rentals_return_matching_catalog_item(tmp_path):
    tools = make_tools(tmp_path)
    answer = tools.run(
        "search_rentals", {"keyword": "seating"}, customer("What seating do you have?")
    )
    assert "CHR-001" in answer
    assert "CHR-002" in answer


def test_estimate_cost_requires_customer_giving_id_and_quantity(tmp_path):
    tools = make_tools(tmp_path)
    answer = tools.run(
        "estimate_cost",
        {"rental_id": "CHR-001", "quantity": "100"},
        customer("How much for 100 of CHR-001?"),
    )
    assert "$500.00" in answer


def test_quote_lookup_finds_quote(tmp_path):
    tools = make_tools(tmp_path)
    answer = tools.run(
        "look_up_quote", {"quote_id": "Q001"}, customer("What's in quote Q001?")
    )
    assert "Q001" in answer
    assert "$500.00" in answer


def test_change_request_waits_for_staff(tmp_path):
    tools = make_tools(tmp_path)
    answer = tools.run(
        "request_event_date_change",
        {"quote_id": "Q001", "new_date": "2027-07-10"},
        customer("Can I move Q001 to 2027-07-10?"),
    )
    assert "sent to staff" in answer
    assert database.find_quote(tools.db_file, "Q001")["event_date"] == "2027-06-12"


def test_missing_quote_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    answer = tools.run(
        "request_guest_count_change",
        {"quote_id": "Q001", "new_count": "120"},
        customer("Please change my guest count to 120."),
    )
    assert "has not provided" in answer
    assert database.waiting_request(tools.db_file) == []


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    assert "no tool named" in tools.run("make_payment", {}, customer("pay now"))
