import database
from agent import SupportChatbot
from fake_model import FakeModel
from tools import SetPieceTools


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Sunny", "Be friendly.", SetPieceTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_quote", {"quote_id": "Q001"}),
            {"text": "I pulled up the details for quote Q001."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Can you check my quote Q001?")
    assert "Quote Q001" in bot.history[1]["content"]


def test_made_up_date_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_event_date_change",
                {"quote_id": "Q001", "new_date": "2027-08-15"},
            ),
            {"text": "What new date would you like to request?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please change the date on quote Q001")
    assert database.waiting_request(bot.tools.db_file) == []
