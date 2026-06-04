"""
Core voice agent logic for Tech-Hub.
Handles repair status lookups, booking storage, call logging.
"""

import json
import sqlite3
import asyncio
from datetime import datetime
from pathlib import Path
import uuid


class VoiceAgent:
    """Async voice agent for handling Twilio callbacks."""
    
    def __init__(self, data_dir="data"):
        """Initialize agent with data directory."""
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        self.repair_db = self.data_dir / "repairs.json"
        self.bookings_db = self.data_dir / "bookings.db"
        self.calls_log = self.data_dir / "calls.log"
        
        self._init_databases()
    
    def _init_databases(self):
        """Initialize JSON and SQLite databases."""
        # Repair status JSON file
        if not self.repair_db.exists():
            sample_repairs = {
                "123456": "Your laptop repair is complete and ready for pickup.",
                "234567": "Your repair is in progress. We expect completion by tomorrow.",
                "345678": "Your repair is scheduled. Our technician will start work today."
            }
            with open(self.repair_db, "w") as f:
                json.dump(sample_repairs, f, indent=2)
        
        # Bookings SQLite database
        if not self.bookings_db.exists():
            conn = sqlite3.connect(self.bookings_db)
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE bookings (
                    id TEXT PRIMARY KEY,
                    phone TEXT NOT NULL,
                    time_slot TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    confirmed INTEGER DEFAULT 0
                )
            """)
            conn.commit()
            conn.close()
    
    async def get_repair_status(self, ticket_number: str) -> str:
        """
        Look up repair ticket status from JSON file.
        
        Args:
            ticket_number: 6-digit repair ticket number
            
        Returns:
            Status message or None if ticket not found
        """
        try:
            await asyncio.sleep(0)  # Yield to event loop
            
            with open(self.repair_db, "r") as f:
                repairs = json.load(f)
            
            return repairs.get(ticket_number, None)
            
        except Exception as e:
            print(f"Error fetching repair status: {e}")
            return None
    
    async def store_booking(self, phone: str, time_slot: str) -> str:
        """
        Store service appointment booking in SQLite database.
        
        Args:
            phone: Caller's phone number
            time_slot: "morning", "afternoon", or "evening"
            
        Returns:
            Booking reference ID
        """
        try:
            await asyncio.sleep(0)  # Yield to event loop
            
            booking_id = str(uuid.uuid4())[:8].upper()  # Short reference
            
            conn = sqlite3.connect(self.bookings_db)
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO bookings (id, phone, time_slot) VALUES (?, ?, ?)",
                (booking_id, phone, time_slot)
            )
            conn.commit()
            conn.close()
            
            print(f"Booking stored: {booking_id} for {phone} at {time_slot}")
            return booking_id
            
        except Exception as e:
            print(f"Error storing booking: {e}")
            return "ERROR"
    
    async def log_call(self, call_sid: str, action: str, duration: int = 0):
        """
        Log all incoming calls to a file for analytics.
        
        Args:
            call_sid: Twilio call session ID
            action: What the caller did (1, 2, 3, repair_status_XXX, etc.)
            duration: Call duration in seconds
        """
        try:
            await asyncio.sleep(0)  # Yield to event loop
            
            timestamp = datetime.now().isoformat()
            log_entry = {
                "call_sid": call_sid,
                "timestamp": timestamp,
                "action": action,
                "duration": duration
            }
            
            # Append to JSONL file (one JSON object per line)
            with open(self.calls_log, "a") as f:
                f.write(json.dumps(log_entry) + "\n")
            
        except Exception as e:
            print(f"Error logging call: {e}")
    
    async def get_booking_history(self, phone: str, limit: 10) -> list:
        """
        Retrieve booking history for a phone number.
        
        Args:
            phone: Phone number to look up
            limit: Max number of records to return
            
        Returns:
            List of booking records
        """
        try:
            await asyncio.sleep(0)
            
            conn = sqlite3.connect(self.bookings_db)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT * FROM bookings WHERE phone = ? ORDER BY created_at DESC LIMIT ?",
                (phone, limit)
            )
            
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            return results
            
        except Exception as e:
            print(f"Error fetching booking history: {e}")
            return []
    
    async def get_analytics(self) -> dict:
        """
        Get call analytics from the log file.
        
        Returns:
            Dictionary with stats (total calls, popular actions, etc.)
        """
        try:
            await asyncio.sleep(0)
            
            if not self.calls_log.exists():
                return {"total_calls": 0, "actions": {}}
            
            actions = {}
            total_calls = 0
            
            with open(self.calls_log, "r") as f:
                for line in f:
                    if line.strip():
                        entry = json.loads(line)
                        action = entry.get("action", "unknown")
                        actions[action] = actions.get(action, 0) + 1
                        total_calls += 1
            
            return {
                "total_calls": total_calls,
                "actions": actions
            }
            
        except Exception as e:
            print(f"Error calculating analytics: {e}")
            return {"total_calls": 0, "actions": {}}


# Example usage for testing (don't run in production)
async def test_agent():
    """Test the agent locally."""
    agent = VoiceAgent()
    
    # Test repair status lookup
    status = await agent.get_repair_status("123456")
    print(f"Repair status: {status}")
    
    # Test booking
    booking_id = await agent.store_booking("+919876543210", "afternoon")
    print(f"Booking ID: {booking_id}")
    
    # Test logging
    await agent.log_call("CA1234567890", "option_1")
    
    # Test analytics
    stats = await agent.get_analytics()
    print(f"Analytics: {stats}")


if __name__ == "__main__":
    asyncio.run(test_agent())
