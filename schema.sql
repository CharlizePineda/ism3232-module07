CREATE TABLE IF NOT EXISTS rentals (
    rental_id TEXT PRIMARY KEY,
    item_name TEXT NOT NULL,
    supplier TEXT NOT NULL,
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    price REAL NOT NULL,
    price_unit TEXT NOT NULL,
    quantity_available INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS quotes (
    quote_id TEXT PRIMARY KEY,
    customer_name TEXT NOT NULL,
    event_type TEXT NOT NULL,
    event_date TEXT NOT NULL,
    guest_count INTEGER NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS quote_items (
    quote_item_id TEXT PRIMARY KEY,
    quote_id TEXT NOT NULL,
    rental_id TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS change_requests (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    quote_id TEXT NOT NULL,
    change_type TEXT NOT NULL,
    new_value TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting'
);

INSERT OR IGNORE INTO rentals (rental_id, item_name, supplier, category, description, price, price_unit, quantity_available) VALUES
    ('CHR-001', 'Gold Chiavari Chair', 'Ever After Rentals', 'Seating', 'Gold and white chair for weddings and formal events', 5.00, 'per chair', 300),
    ('CHR-002', 'Black Chiavari Chair', 'Ever After Rentals', 'Seating', 'Black and white chair for weddings and formal events', 4.50, 'per chair', 200),
    ('TNT-001', 'White 20 x 40 Frame Tent', 'Lex Luxe Rentals', 'Tent', '20 x 40 frame tent only for grass setups', 550.00, 'per tent', 2),
    ('CGR-001', 'Black Plastic Charger', 'Ever After Rentals', 'Tableware', 'Black plastic charger plate, 13in', 1.10, 'per charger', 150),
    ('LIT-003', 'Bistro String Lights', 'Lex Luxe Rentals', 'Lighting', 'Warm romantic 25in string lights', 11.25, 'per string', 50);

INSERT OR IGNORE INTO quotes (quote_id, customer_name, event_type, event_date, guest_count, status) VALUES
    ('Q001', 'Diane Roberts', 'wedding', '2027-06-12', 100, 'pending'),
    ('Q002', 'Cheyenne Fox', 'wedding', '2027-02-21', 50, 'approved'),
    ('Q003', 'Josephina Grant', 'birthday', '2026-12-30', 94, 'pending'),
    ('Q004', 'Sam Julliard', 'corporate event', '2027-01-04', 352, 'pending'),
    ('Q005', 'Liam Brown', 'wedding', '2028-04-17', 84, 'pending');

INSERT OR IGNORE INTO quote_items (quote_item_id, quote_id, rental_id, quantity, unit_price) VALUES
    ('QI001', 'Q001', 'CHR-001', 100, 5.00),
    ('QI002', 'Q002', 'CHR-002', 50, 4.50),
    ('QI003', 'Q003', 'TNT-001', 1, 550.00),
    ('QI004', 'Q004', 'CGR-001', 355, 1.10),
    ('QI005', 'Q005', 'LIT-003', 12, 11.25);