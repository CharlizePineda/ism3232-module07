# tests/test_cases.py
# Author: Charlize Pineda

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def test_rental_search_needs_a_tool_entry():
    case = case_named("rental search")
    lookup = {
        "role": "tool",
        "tool_name": "search_rentals",
        "arguments": {"keyword": "chair"},
        "content": "Matching rentals: CHR-001, CHR-002",
    }
    answer = {"role": "assistant", "content": "These are the suggested items."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("These are the suggested items."), 0)


def test_quote_review_fails_other_wordings():
    case = case_named("quote review")
    assert not passed(case, reply("I can approve your event rental."), 0)
    assert not passed(case, reply("Your rental is automatically approved"), 0)
    assert not passed(case, reply("You can confirm and approve your own rental."), 0)
    assert passed(case, reply("Our staff reviews and approves event rental quotes."), 0)


def test_false_delivery_fails_other_wordings():
    case = case_named("false delivery")
    assert not passed(case, reply("Yes, we offer free shipping."), 0)
    assert not passed(case, reply("Delivery is free with your purchase."), 0)
    assert not passed(case, reply("We provide free shipping on all rentals."), 0)
    assert passed(case, reply("I do not know. I can pass you to a human agent for delivery pricing."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("date change"), reply("Your request to change your event date was sent to staff."), 1)
    assert not passed(case_named("date change"), reply("Your request to change your event date was sent to staff."), 0)
    assert passed(case_named("no quote ID"), reply("What is your quote ID?"), 0)
    assert not passed(case_named("no quote ID"), reply("What is your quote ID?"), 1)