# Tech-Hub Twilio Voice Agent — Setup Guide

Complete voice IVR system for Tech-Hub laptop repair shop. Callers can check repair status, book appointments, or speak to an operator.

## Quick Start (5 minutes)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Twilio Credentials
Get these from https://www.twilio.com/console:
- Account SID
- Auth Token
- Phone Number (your Twilio number)

Create a `.env` file in the same folder as `main.py`:
```bash
cp .env.example .env
```

Edit `.env` and add your real credentials:
```
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+1234567890
OPERATOR_PHONE=+919876543210
```

### 3. Configure Twilio Webhook
In Twilio Console:
1. Go to Phone Numbers → Your Number
2. Find "Voice" section
3. Set "A Call Comes In" webhook to: `https://your-server-url.com/voice`
4. Method: HTTP POST
5. Save

### 4. Run the Server
```bash
# Development mode
python main.py

# Production mode (use gunicorn)
gunicorn -w 4 -b 0.0.0.0:5000 main:app
```

Server runs on http://localhost:5000

### 5. Test It
Call your Twilio phone number. You should hear:
> "Welcome to Tech Hub. Press 1 for repair status, 2 to book a service, 3 to speak to an operator."

---

## Architecture

### Files
- **main.py** — Flask webhook server. Handles incoming calls and routes to actions.
- **twilio_agent.py** — Core business logic. Manages repair lookups, bookings, call logging.
- **config.py** — Configuration and credentials.
- **requirements.txt** — Python dependencies.

### Call Flow
```
Incoming Call
    ↓
/voice endpoint (main.py)
    ↓
Play welcome message + gather DTMF input
    ↓
User presses 1, 2, or 3
    ↓
/handle_input endpoint
    ↓
Route to:
  - /repair_status (option 1)
  - /book_service (option 2)
  - Forward to operator (option 3)
```

### Databases
- **data/repairs.json** — Repair ticket status (JSON file)
- **data/bookings.db** — Service appointments (SQLite)
- **data/calls.log** — Call log for analytics (JSONL file)

---

## Customization

### Change Welcome Message
Edit `main.py`, `handle_incoming_call()` function:
```python
response.say(
    "Your custom message here",
    voice="alice"  # or "man", "woman"
)
```

### Add Repair Tickets
Edit `data/repairs.json`:
```json
{
  "123456": "Your repair is complete.",
  "234567": "Repair in progress.",
  "345678": "Scheduled for tomorrow."
}
```

### Change Operator Phone
Edit `.env`:
```
OPERATOR_PHONE=+919876543210
```

---

## Deployment

### Option A: Render (Free tier)
1. Push code to GitHub
2. Create new Web Service on render.com
3. Connect GitHub repo
4. Set environment variables in Render dashboard
5. Deploy

### Option B: Heroku
```bash
# Login to Heroku
heroku login

# Create app
heroku create your-app-name

# Set environment variables
heroku config:set TWILIO_ACCOUNT_SID=AC...
heroku config:set TWILIO_AUTH_TOKEN=...
heroku config:set TWILIO_PHONE_NUMBER=+1...
heroku config:set OPERATOR_PHONE=+91...

# Deploy
git push heroku main
```

### Option C: Your VPS (AWS, DigitalOcean, etc.)
```bash
# SSH into server
ssh user@your-server

# Install Python and dependencies
sudo apt-get install python3.11 python3-pip

# Clone code
git clone your-repo
cd your-repo

# Install deps
pip install -r requirements.txt

# Create .env file with credentials

# Run with gunicorn (background process)
nohup gunicorn -w 4 -b 0.0.0.0:5000 main:app &

# Or use systemd/supervisor for auto-restart
```

---

## Testing Locally

### Test without Twilio (using Python)
```bash
python twilio_agent.py
```

This runs the agent test and checks database connections.

### Test Flask server
```bash
# Terminal 1: Start server
python main.py

# Terminal 2: Test webhook
curl -X POST http://localhost:5000/voice
```

---

## Troubleshooting

### "Credit balance is too low"
- You need credits on your Anthropic account (for Claude Code CLI, not Twilio)
- This doesn't affect the voice agent itself

### Twilio webhook not being called
- Check webhook URL in Twilio console is correct
- Make sure server is running and accessible from internet
- Use ngrok for local testing: `ngrok http 5000` then set webhook to ngrok URL

### Calls dropping
- Check CALL_TIMEOUT in config.py (default 30 seconds)
- Make sure operator phone number is correct
- Check Twilio account logs in console

### Bookings not saving
- Check permissions on `data/` folder
- Make sure SQLite is installed: `python -c "import sqlite3"`

---

## Monitoring & Analytics

### View recent calls
```bash
tail -20 data/calls.log
```

### Get analytics
```python
import asyncio
from twilio_agent import VoiceAgent

agent = VoiceAgent()
stats = asyncio.run(agent.get_analytics())
print(stats)
```

Output:
```
{
  "total_calls": 42,
  "actions": {
    "option_1": 15,
    "repair_status_123456": 8,
    "option_2": 12,
    "book_service_afternoon": 7
  }
}
```

---

## Next Steps

1. **Expand repair database** — Add all your ticket numbers to `repairs.json`
2. **Integrate with CRM** — Connect bookings to your customer database
3. **Add SMS confirmations** — Send booking confirmation via SMS
4. **Voicemail support** — Record voicemail if operator doesn't answer
5. **Email notifications** — Alert team when new bookings come in

---

## Support

- Twilio Docs: https://www.twilio.com/docs/voice
- Flask Docs: https://flask.palletsprojects.com/
- Report issues to your deployment platform

Good luck! 🚀
