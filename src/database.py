import sqlite3
import os
from src.schemas import TravelDetails

class DatabaseManager:
    def __init__(self, db_path: str = "travel_data.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initialize the database and create table if not exists."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS travel_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                contact TEXT,
                email TEXT,
                destination TEXT,
                duration TEXT,
                number_of_persons INTEGER,
                hotel_preferences TEXT,
                attraction_preferences TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()

    def save_request(self, details: TravelDetails):
        """Save a travel request to the database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO travel_requests (
                name, contact, email, destination, duration, 
                number_of_persons, hotel_preferences, attraction_preferences
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            details.name,
            details.contact,
            details.email,
            details.destination,
            details.duration,
            details.number_of_persons,
            details.hotel_preferences,
            details.attraction_preferences
        ))
        
        conn.commit()
        conn.close()
        print(f"Saved travel request for {details.name} to database.")

    def get_all_requests(self):
        """Retrieve all travel requests from the database."""
        conn = sqlite3.connect(self.db_path)
        # return rows as dictionaries for easier reading
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM travel_requests')
        rows = cursor.fetchall()
        
        requests = [dict(row) for row in rows]
        conn.close()
        return requests
