# main.py
# Author: Charlize Pineda

from agent import SupportChatbot
from database import (
    all_quotes,
    approve_request,
    create_tables,
    reject_request,
    waiting_request,
)
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import SetPieceTools

create_tables(DB_FILE)
bot = SupportChatbot(
    "Tally", INSTRUCTIONS, SetPieceTools(DB_FILE), OllamaModel(MODEL_NAME)
)

print("Type a message, or type quit to stop.")
user_message = input("You: ")
while user_message != "quit":
    print(f"{bot.name}: {bot.respond(user_message)}")
    user_message = input("You: ")

print(f"Messages in this conversation: {len(bot.history)}")

print("Staff review")
for request in waiting_request(DB_FILE):
    number = request["number"]
    print(
        f"Request {number}: {request['quote_id']} "
        f"{request['change_type']} to {request['new_value']}"
    )
    answer = input("Approve? yes or no: ")
    if answer == "yes":
        print(approve_request(DB_FILE, number))
    elif answer == "no":
        print(reject_request(DB_FILE, number))
    else:
        print(f"Request {number} is still waiting.")

for quote in all_quotes(DB_FILE):
    print(quote["quote_id"], quote["event_date"], quote["guest_count"])
