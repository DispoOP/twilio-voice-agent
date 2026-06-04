"""
Twilio Voice Agent for Tech-Hub Laptop Repair Shop
Main Flask webhook handler for incoming calls
"""

from flask import Flask, request
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse
import asyncio
import os
from dotenv import load_dotenv
load_dotenv()
from twilio_agent import VoiceAgent

app = Flask(__name__)

# Load config
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER", "")

twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
voice_agent = VoiceAgent()


@app.route("/voice", methods=["POST"])
def handle_incoming_call():
    """
    Webhook endpoint for incoming Twilio calls.
    Responds with IVR menu.
    """
    response = VoiceResponse()
    
    # Welcome message
    response.say(
        "Welcome to Tech Hub. Press 1 for repair status, 2 to book a service, 3 to speak to an operator.",
        voice="alice"
    )
    
    # Gather DTMF input (digits 1, 2, or 3)
    gather = response.gather(
        num_digits=1,
        action="/handle_input",
        method="POST",
        timeout=5
    )
    
    return str(response)


@app.route("/handle_input", methods=["POST"])
def handle_input():
    """
    Handle DTMF input from caller.
    Routes to appropriate agent function.
    """
    digits = request.form.get("Digits", "")
    call_sid = request.form.get("CallSid", "")
    
    response = VoiceResponse()
    
    try:
        if digits == "1":
            # Option 1: Repair Status
            response.say(
                "What is your repair ticket number?",
                voice="alice"
            )
            gather = response.gather(
                num_digits=6,
                action="/repair_status",
                method="POST",
                timeout=5
            )
            
        elif digits == "2":
            # Option 2: Book Service
            response.say(
                "Thank you for choosing Tech Hub. When would you prefer? Press 1 for morning, 2 for afternoon, or 3 for evening.",
                voice="alice"
            )
            gather = response.gather(
                num_digits=1,
                action="/book_service",
                method="POST",
                timeout=5
            )
            
        elif digits == "3":
            # Option 3: Speak to Operator
            response.say(
                "Connecting you to an operator. Please hold.",
                voice="alice"
            )
            # Forward to operator phone number (configure in config.py)
            response.dial(os.getenv("OPERATOR_PHONE", "+919999999999"))
            
        else:
            response.say("Invalid selection. Please try again.", voice="alice")
            response.redirect("/voice")
            
    except Exception as e:
        print(f"Error handling input: {e}")
        response.say("Sorry, an error occurred. Please try again.", voice="alice")
        response.redirect("/voice")
    
    # Log the call
    asyncio.run(voice_agent.log_call(call_sid, digits))
    
    return str(response)


@app.route("/repair_status", methods=["POST"])
def repair_status():
    """
    Look up repair ticket status and read it aloud.
    """
    ticket_number = request.form.get("Digits", "")
    call_sid = request.form.get("CallSid", "")
    
    response = VoiceResponse()
    
    try:
        # Look up status from JSON file
        status = asyncio.run(voice_agent.get_repair_status(ticket_number))
        
        if status:
            response.say(f"Your repair ticket {ticket_number} status is: {status}", voice="alice")
        else:
            response.say(f"Ticket {ticket_number} not found. Please try again.", voice="alice")
            response.redirect("/voice")
            
        response.say("Thank you for calling Tech Hub. Goodbye.", voice="alice")
        response.hangup()
        
    except Exception as e:
        print(f"Error fetching repair status: {e}")
        response.say("Sorry, we could not retrieve your status. Please call back later.", voice="alice")
        response.hangup()
    
    # Log the call
    asyncio.run(voice_agent.log_call(call_sid, f"repair_status_{ticket_number}"))
    
    return str(response)


@app.route("/book_service", methods=["POST"])
def book_service():
    """
    Handle service appointment booking.
    """
    time_slot = request.form.get("Digits", "")
    call_sid = request.form.get("CallSid", "")
    caller_phone = request.form.get("From", "")
    
    response = VoiceResponse()
    
    try:
        time_map = {"1": "morning", "2": "afternoon", "3": "evening"}
        slot = time_map.get(time_slot, "unknown")
        
        # Store booking
        booking_id = asyncio.run(voice_agent.store_booking(caller_phone, slot))
        
        response.say(
            f"Thank you! Your appointment has been booked for {slot}. Your booking reference is {booking_id}. "
            f"We will call you to confirm. Thank you for choosing Tech Hub. Goodbye.",
            voice="alice"
        )
        response.hangup()
        
    except Exception as e:
        print(f"Error booking service: {e}")
        response.say("Sorry, we could not complete your booking. Please call back later.", voice="alice")
        response.hangup()
    
    # Log the call
    asyncio.run(voice_agent.log_call(call_sid, f"book_service_{time_slot}"))
    
    return str(response)


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return {"status": "ok"}, 200


if __name__ == "__main__":
    # Run Flask development server on port 5000
    # For production, use gunicorn: gunicorn -w 4 main:app
    app.run(host="0.0.0.0", port=5000, debug=False)
