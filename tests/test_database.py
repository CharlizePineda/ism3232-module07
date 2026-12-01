import database


def make_db(tmp_path):
    db_file = tmp_path / "setpiece_test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)
    assert len(database.search_rentals(db_file, "Chiavari")) == 2
    assert len(database.all_quotes(db_file)) == 5


def test_find_rentals_needs_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    assert (
        database.find_rentals(db_file, "CHR-001")["item_name"] == "Gold Chiavari Chair"
    )
    assert database.find_rentals(db_file, "CHR-00") is None


def test_sql_in_rental_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_rentals(db_file, "CHR-001' OR '1'='1") is None


def test_change_request_gets_number_and_waits(tmp_path):
    db_file = make_db(tmp_path)
    number = database.add_change_request(db_file, "Q001", "event date", "2027-07-10")
    request = database.find_request(db_file, number)
    assert number == 1
    assert request["status"] == "waiting"
    assert database.waiting_request(db_file) == [request]


def test_approve_changes_quote_once(tmp_path):
    db_file = make_db(tmp_path)
    number = database.add_change_request(db_file, "Q001", "event date", "2027-07-10")
    assert database.approve_request(db_file, number) == "Request 1 approved."
    assert database.find_quote(db_file, "Q001")["event_date"] == "2027-07-10"
    assert database.approve_request(db_file, number) == "Request 1 is already approved."
    assert database.waiting_request(db_file) == []


def test_reject_does_not_change_quote_or_allow_later_approval(tmp_path):
    db_file = make_db(tmp_path)
    original = database.find_quote(db_file, "Q001")["guest_count"]
    number = database.add_change_request(db_file, "Q001", "guest count", "120")
    assert database.reject_request(db_file, number) == "Request 1 rejected."
    assert database.find_quote(db_file, "Q001")["guest_count"] == original
    assert database.approve_request(db_file, number) == "Request 1 is already rejected."


def test_status_report_counts_quotes(tmp_path):
    db_file = make_db(tmp_path)
    report = database.status_report(db_file)
    assert report == [
        {"status": "approved", "quotes": 1},
        {"status": "pending", "quotes": 4},
    ]


def test_set_rental_quantity(tmp_path):
    db_file = make_db(tmp_path)
    database.set_rental_quantity(db_file, "CHR-001", 250)
    assert database.find_rentals(db_file, "CHR-001")["quantity_available"] == 250


def test_set_rental_quantity_unchanged(tmp_path):
    db_file = make_db(tmp_path)
    database.set_rental_quantity(db_file, "CHR-001", 250)
    database.set_rental_quantity(db_file, "CHR-002", 200)
    assert database.find_rentals(db_file, "CHR-001")["quantity_available"] == 250
    assert database.find_rentals(db_file, "CHR-002")["quantity_available"] == 200
