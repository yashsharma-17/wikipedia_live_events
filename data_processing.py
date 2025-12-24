import duckdb
from data_ingestion import stream_wikipedia_changes

class WikipediaEventProcessor:
    
    def __init__(self, db_path='wikipedia_events.db'):
        self.db_path = db_path
        self.conn = duckdb.connect(db_path)
        self.batch_size = 50
        self.event_buffer = []
        self.setup_db()
    
    def setup_db(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS wikipedia_events (
                id INTEGER PRIMARY KEY,
                timestamp STRING,
                user STRING,
                wiki STRING,
                title STRING,
                comment STRING,
                length_change INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print(f"Database ready: {self.db_path}")
    
    def is_valid(self, event):
        required = ['timestamp', 'user', 'wiki', 'title', 'length_change']
        
        for field in required:
            if field not in event or event[field] is None:
                return False
        
        if not isinstance(event['user'], str) or not event['user'].strip():
            return False
        if not isinstance(event['wiki'], str) or not event['wiki'].strip():
            return False
        if not isinstance(event['title'], str) or not event['title'].strip():
            return False
        if not isinstance(event['length_change'], int):
            return False
        
        return True
    
    def add(self, event):
        if not self.is_valid(event):
            return False
        
        self.event_buffer.append(event)
        
        if len(self.event_buffer) >= self.batch_size:
            self.save()
        
        return True
    
    def save(self):
        if not self.event_buffer:
            return
        
        try:
            values = [
                (e['timestamp'], e['user'], e['wiki'], e['title'], 
                 e.get('comment', ''), e['length_change'])
                for e in self.event_buffer
            ]
            
            self.conn.executemany(
                "INSERT INTO wikipedia_events (timestamp, user, wiki, title, comment, length_change) VALUES (?, ?, ?, ?, ?, ?)",
                values
            )
            
            print(f"Saved {len(self.event_buffer)} events")
            self.event_buffer = []
            
        except Exception as e:
            print(f"Error saving: {e}")
            self.event_buffer = []
    
    def close(self):
        self.conn.close()


# if __name__ == "__main__":
#     processor = WikipediaEventProcessor()
#     for event in stream_wikipedia_changes():
#         processor.add(event)
#     processor.save()
#     processor.close()
