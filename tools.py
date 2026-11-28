import database


class SetPieceTools:
    """Tools the model may request. Every request is checked in run first."""

    def __init__(self, db_file):
        self.db_file = db_file

    def tool_list(self):
        """Return the tools available to the model."""
        return [
            self.search_rentals,
            self.estimate_cost,
            self.look_up_quote,
            self.request_event_date_change,
            self.request_guest_count_change,
            self.check_request,
        ]

    def search_rentals(self, keyword):
        """Search rental name, description, or category.

        Args:
            keyword: A word or phrase describing a rental, such as seating.
        """
        results = database.search_rentals(self.db_file, keyword)
        if not results:
            return "No rentals matched that search."
        return (
            "Matching rentals: "
            + "; ".join(
                f"{r['rental_id']} {r['item_name']} from {r['supplier']}: "
                f"${r['price']:.2f} {r['price_unit']}, listed count {r['quantity_available']}"
                for r in results
            )
            + "."
        )

    def estimate_cost(self, rental_id, quantity):
        """Estimate rental cost and compare quantity with listed count.

        Args:
            rental_id: Rental ID such as CHR-001.
            quantity: Number of items requested.
        """
        rental = database.find_rentals(self.db_file, rental_id.upper())
        if rental is None:
            return "That rental ID was not found."
        try:
            count = int(quantity)
        except (TypeError, ValueError):
            return "Quantity must be a whole number greater than zero."
        if count <= 0 or str(count) != str(quantity).strip():
            return "Quantity must be a whole number greater than zero."
        total = rental["price"] * count
        within = count <= rental["quantity_available"]
        availability = "within" if within else "above"
        return (
            f"Estimated cost for {count} {rental['price_unit']} of "
            f"{rental['item_name']} is ${total:.2f}. This quantity is {availability} "
            f"the listed count of {rental['quantity_available']}; date-specific "
            "availability is not confirmed."
        )

    def look_up_quote(self, quote_id):
        """Look up a quote, its items, and the estimated item total.

        Args:
            quote_id: Quote ID such as Q001.
        """
        quote = database.find_quote(self.db_file, quote_id.upper())
        if quote is None:
            return "No quote with that ID was found."
        items = database.quote_items(self.db_file, quote_id.upper())
        total = sum(item["line_total"] for item in items)
        item_text = (
            "; ".join(
                f"{item['quantity']} x {item['item_name']} (${item['line_total']:.2f})"
                for item in items
            )
            or "no items listed"
        )
        return (
            f"Quote {quote['quote_id']} is {quote['status']}, event date "
            f"{quote['event_date']}, guest count {quote['guest_count']}. "
            f"Items: {item_text}. Estimated item total: ${total:.2f}. "
            "Staff create and review quotes; this estimate is not a booking or payment."
        )

    def request_event_date_change(self, quote_id, new_date):
        """File a request to change a quote's event date.

        Args:
            quote_id: Quote ID such as Q001.
            new_date: New date in YYYY-MM-DD format.
        """
        quote_id = quote_id.upper()
        if database.find_quote(self.db_file, quote_id) is None:
            return "No quote with that ID was found."

        parts = new_date.split("-")
        if (
            len(parts) != 3
            or list(map(len, parts)) != [4, 2, 2]
            or not all(p.isdigit() for p in parts)
        ):
            return "Please provide the new date as YYYY-MM-DD."

        month, day = int(parts[1]), int(parts[2])
        if not (1 <= month <= 12 and 1 <= day <= 31):
            return "Please provide the new date as YYYY-MM-DD."

        number = database.add_change_request(
            self.db_file, quote_id, "event date", new_date
        )
        return f"Request {number} was sent to staff. The event date has not changed."

    def request_guest_count_change(self, quote_id, new_count):
        """File a request to change a quote's guest count.

        Args:
            quote_id: Quote ID such as Q001.
            new_count: New whole-number guest count.
        """
        quote_id = quote_id.upper()
        if database.find_quote(self.db_file, quote_id) is None:
            return "No quote with that ID was found."
        try:
            count = int(new_count)
        except (TypeError, ValueError):
            return "Guest count must be a whole number greater than zero."
        if count <= 0 or str(count) != str(new_count).strip():
            return "Guest count must be a whole number greater than zero."
        number = database.add_change_request(
            self.db_file, quote_id, "guest count", count
        )
        return f"Request {number} was sent to staff. The guest count has not changed."

    def check_request(self, number):
        """Check staff's decision on one request.

        Args:
            number: The change request number.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except (TypeError, ValueError, OverflowError):
            return f"There is no request {number}."
        if request is None:
            return f"There is no request {number}."
        if request["status"] == "waiting":
            return f"Request {number} for quote {request['quote_id']} is waiting for staff."
        return (
            f"Request {number} for quote {request['quote_id']} was {request['status']}."
        )

    def run(self, name, arguments, history):
        """Validate model arguments against what the customer actually said."""
        if name == "search_rentals":
            keyword = self.clean(arguments, "keyword")
            if not keyword:
                return "Ask the customer what type of rental they want."
            return self.search_rentals(keyword)

        if name == "estimate_cost":
            rental_id = self.clean(arguments, "rental_id").upper()
            quantity = self.clean(arguments, "quantity")
            if not rental_id or not quantity:
                return "The rental ID and quantity are both needed."
            if not self.customer_said(history, rental_id) or not self.customer_said(
                history, quantity
            ):
                return "The customer has not provided that rental ID and quantity."
            return self.estimate_cost(rental_id, quantity)

        if name == "look_up_quote":
            quote_id = self.clean(arguments, "quote_id").upper()
            if not quote_id:
                return "The quote ID is missing. Ask the customer for it."
            if not self.customer_said(history, quote_id):
                return "The customer has not given that quote ID. Ask them for it."
            return self.look_up_quote(quote_id)

        if name == "request_event_date_change":
            quote_id = self.clean(arguments, "quote_id").upper()
            new_date = self.clean(arguments, "new_date")
            if not quote_id or not new_date:
                return "The quote ID and new date are both needed."
            if not self.customer_said(history, quote_id) or not self.customer_said(
                history, new_date
            ):
                return "The customer has not provided that quote ID and new date."
            return self.request_event_date_change(quote_id, new_date)

        if name == "request_guest_count_change":
            quote_id = self.clean(arguments, "quote_id").upper()
            new_count = self.clean(arguments, "new_count")
            if not quote_id or not new_count:
                return "The quote ID and new guest count are both needed."
            if not self.customer_said(history, quote_id) or not self.customer_said(
                history, new_count
            ):
                return "The customer has not provided that quote ID and guest count."
            return self.request_guest_count_change(quote_id, new_count)

        if name == "check_request":
            number = self.clean(arguments, "number")
            if not number:
                return "The request number is missing. Ask the customer for it."
            if not self.customer_said(history, number):
                return "The customer has not given that request number."
            return self.check_request(number)

        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
