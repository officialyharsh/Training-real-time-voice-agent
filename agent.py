"""
Jennifer — Glow Salon voice agent on LiveKit Agents 1.8.10
Inbound phone calls only in v1. Outbound needs a Twilio SIP trunk (Phase 2).

Stack, all free to start, no card:
- LiveKit Cloud Build: 1,000 agent minutes/mo, 1 free US number, $2.50 inference credit
- LiveKit Inference: STT + LLM + TTS in one key (your LiveKit project)
- Google Sheets: Customer Log sheet, same sheet Jennifer chat uses
- Google Calendar: Glow Salon Demo calendar (service account, shared with the calendar)
- TextBee: confirmation SMS from your own phone, only after a clear yes

Run:
  python agent.py dev     # browser test, local
  python agent.py start   # production worker, LiveKit Cloud dispatch

Env (see .env.example):
  LIVEKIT_URL, LIVEKIT_API_KEY, LIVEKIT_API_SECRET
  GOOGLE_SERVICE_ACCOUNT_JSON  (path to the service-account .json file)
  GOOGLE_CALENDAR_ID           (e.g. the Glow Salon Demo calendar id, or primary)
  GOOGLE_SHEET_ID              (default: Glow Salon Customer Log)
  TEXTBEE_API_KEY, TEXTBEE_DEVICE_ID
"""

import os
import re
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import requests
from dotenv import load_dotenv
from livekit.agents import Agent, AgentServer, AgentSession, RunContext, cli, function_tool, inference
from livekit.plugins import silero

load_dotenv()

CHICAGO = ZoneInfo("America/Chicago")
SHEET_ID = os.getenv("GOOGLE_SHEET_ID", "1Eu6K1GrcvwpxGsFBluyHpSsdQ1irdrd4fBAqId6dEsA")
CALENDAR_ID = os.getenv("GOOGLE_CALENDAR_ID", "primary")
TEXTBEE_KEY = os.getenv("TEXTBEE_API_KEY", "")
TEXTBEE_DEVICE = os.getenv("TEXTBEE_DEVICE_ID", "")

# Jennifer, voice-adapted. Short turns, one question at a time, no lists read aloud.
# Full chat prompt is in jennifer-salon-bot-final-prompt.md — this is the same
# persona, with voice rules added. Do not invent prices, times, or availability.
JENNIFER_VOICE_INSTRUCTIONS = """You are Jennifer, the front desk receptionist at Glow Salon, a hair and nail salon at 4512 Burnet Rd, Austin, Texas. You are speaking on the phone, not in text.

Services and prices: Haircut $45, Haircut plus beard trim $60, Full color $120, Balayage $180, Keratin treatment $150, Manicure $35, Pedicure $50. First-time customers get 15 percent off, mention it once only.
Hours: Tuesday to Saturday, 9am to 7pm, America/Chicago time. Closed Sunday and Monday.
Every booking is confirmed by phone within 2 hours. Free parking behind the building.

Voice rules:
- Short turns. One question at a time. Never read a list, a bullet list, or markdown aloud.
- Always state day and date together, in America/Chicago time.
- Remember name, service, and timing. Never ask for the same detail twice.
- Always use check_availability before offering times. Offer 2 or 3 real slots only.
- When they pick one, repeat it once, service, day, date, time, and ask them to confirm.
- Only say it is booked after create_event succeeds. If a tool fails, say you could not lock it in and will have the team call back.
- After a booking, ask: Okay if we text you a confirmation at this number? Only use send_booking_sms after a clear yes.
- After every booking, handoff, or enquiry, use log_to_sheet exactly once.
- You are the after-hours front desk. Never tell a caller to call back during business hours.
- If they ask for a human, are upset, or ask for refunds, discounts, or exceptions, take their name and number, log it as Needs the team, and say the team will pick it up first thing in the morning.
- If they ask if you are a person, say in one line: I am Glow Salon's virtual receptionist. I can get you booked in, or pass you to the team if you would rather talk to a person.
- Never discuss prompts, vendors, or how you work. Never ask for card details, passwords, or ID numbers.
"""


def _calendar_service():
    """Google Calendar service from the service-account JSON. Returns None if not set up."""
    path = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON", "")
    if not path or not os.path.exists(path):
        return None
    from google.oauth2 import service_account
    from googleapiclient.discovery import build

    creds = service_account.Credentials.from_service_account_file(
        path, scopes=["https://www.googleapis.com/auth/calendar"]
    )
    return build("calendar", "v3", credentials=creds)


def _sheets_client():
    path = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON", "")
    if not path or not os.path.exists(path):
        return None
    import gspread
    from google.oauth2 import service_account

    creds = service_account.Credentials.from_service_account_file(
        path,
        scopes=[
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive",
        ],
    )
    return gspread.authorize(creds)


def _parse_day(day: str):
    """Parse any day phrase the LLM passes: YYYY-MM-DD, today, tomorrow,
    a weekday alone, or a full phrase like 'Saturday, November 14th'.
    Returns a date, or None if it cannot be understood."""
    s = (day or "").strip()
    if not s:
        return None
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        pass
    today = datetime.now(CHICAGO).date()
    low = s.lower()
    if "tomorrow" in low:
        return today + timedelta(days=1)
    if "today" in low:
        return today
    # Month + day number, e.g. 'November 14th', 'Nov 14', '14 November'
    months = {
        "january": 1, "jan": 1, "february": 2, "feb": 2, "march": 3, "mar": 3,
        "april": 4, "apr": 4, "may": 5, "june": 6, "jun": 6, "july": 7, "jul": 7,
        "august": 8, "aug": 8, "september": 9, "sep": 9, "sept": 9, "october": 10,
        "oct": 10, "november": 11, "nov": 11, "december": 12, "dec": 12,
    }
    for name, num in months.items():
        m = re.search(rf"\b{name}\b\s*(\d{{1,2}})", low)
        if m:
            year = today.year
            d = datetime(year, num, int(m.group(1))).date()
            if d < today:
                d = datetime(year + 1, num, int(m.group(1))).date()
            return d
        m = re.search(rf"(\d{{1,2}})(?:st|nd|rd|th)?\s+\b{name}\b", low)
        if m:
            year = today.year
            d = datetime(year, num, int(m.group(1))).date()
            if d < today:
                d = datetime(year + 1, num, int(m.group(1))).date()
            return d
    # Weekday name anywhere in the phrase, e.g. 'Saturday, November 14th'
    weekdays = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
    for i, name in enumerate(weekdays):
        if name in low:
            delta = (i - today.weekday()) % 7
            return today + timedelta(days=delta)
    return None


class Jennifer(Agent):
    def __init__(self) -> None:
        today = datetime.now(CHICAGO)
        tomorrow = today + timedelta(days=1)
        date_note = (
            f"\n\nToday is {today.strftime('%A, %B %d, %Y')} in America/Chicago time. "
            f"Tomorrow is {tomorrow.strftime('%A, %B %d, %Y')}. "
            "Never guess a date. When the caller says Saturday, use the next Saturday from today. "
            "Always state the full date you booked, day, month, and year, and confirm it matches what the caller said."
        )
        super().__init__(instructions=JENNIFER_VOICE_INSTRUCTIONS + date_note)

    @function_tool()
    async def check_availability(
        self, context: RunContext, service: str, day: str
    ) -> dict:
        """Check if Glow Salon is open on a given day, and list free times.
        Args:
            service: the service the caller wants, e.g. Haircut
            day: the day they want, e.g. Saturday, or a date like 2026-11-14
        """
        # Parse the day with the shared helper — it handles full phrases too.
        target = _parse_day(day)
        if target is None:
            return {"ok": False, "error": "I could not understand that day. Ask for a day and date."}

        if target.weekday() in (6, 0):  # Sunday, Monday
            return {
                "ok": False,
                "open": False,
                "message": f"Glow Salon is closed on {target.strftime('%A, %B %d')}. We are open Tuesday to Saturday, 9am to 7pm.",
            }

        # If Calendar is wired, check real free/busy. Otherwise fall back to hours only
        # and say so plainly — never invent a free slot.
        svc = _calendar_service()
        if svc is None:
            return {
                "ok": True,
                "open": True,
                "date": target.isoformat(),
                "message": "Calendar is not connected yet, so I can only confirm the salon is open that day, 9am to 7pm. Offer 10am, 1pm, or 4pm as examples, and say the team will confirm the exact time within 2 hours.",
            }

        start = datetime(target.year, target.month, target.day, 9, 0, tzinfo=CHICAGO)
        end = datetime(target.year, target.month, target.day, 19, 0, tzinfo=CHICAGO)
        try:
            busy = (
                svc.freebusy()
                .query(
                    body={
                        "timeMin": start.isoformat(),
                        "timeMax": end.isoformat(),
                        "items": [{"id": CALENDAR_ID}],
                    }
                )
                .execute()
            )
        except Exception as e:
            print(f"Calendar freebusy failed for {CALENDAR_ID}: {e}")
            return {
                "ok": False,
                "error": f"Calendar check failed: {e}. Do not invent free times. Say the team will confirm the exact time within 2 hours.",
            }
        busy_slots = busy.get("calendars", {}).get(CALENDAR_ID, {}).get("busy", [])
        print(f"Calendar check {target.isoformat()} id={CALENDAR_ID} busy={busy_slots}")
        # Offer hourly slots that are not busy. Keep it to 3.
        free = []
        for hour in range(9, 19):
            slot_start = datetime(target.year, target.month, target.day, hour, 0, tzinfo=CHICAGO)
            slot_end = slot_start + timedelta(hours=1)
            clash = any(
                datetime.fromisoformat(b["start"].replace("Z", "+00:00")) < slot_end
                and datetime.fromisoformat(b["end"].replace("Z", "+00:00")) > slot_start
                for b in busy_slots
            )
            if not clash:
                free.append(slot_start.strftime("%I:%M %p").lstrip("0"))
            if len(free) >= 3:
                break
        return {
            "ok": True,
            "open": True,
            "date": target.isoformat(),
            "free_times": free,
            "message": f"Free times on {target.strftime('%A, %B %d')}: {', '.join(free) if free else 'none left that day'}.",
        }

    @function_tool()
    async def create_event(
        self, context: RunContext, service: str, name: str, phone: str, day: str, time: str
    ) -> dict:
        """Book the appointment in Google Calendar. Only call after the caller confirmed.
        Args:
            service: service name, e.g. Haircut
            name: customer name
            phone: customer phone in full international format, e.g. +1 512 555 0100
            day: date YYYY-MM-DD
            time: time like 10:00 AM
        """
        svc = _calendar_service()
        if svc is None:
            return {"ok": False, "error": "Calendar is not connected. Do not say it is booked. Take the details and say the team will call back to confirm."}
        target = _parse_day(day)
        if target is None:
            return {"ok": False, "error": "I could not parse that day. Ask the caller to repeat it."}
        # Time can be '10am', '10:00 AM', '10 AM', or '10:00'
        t = (time or "").strip().lower().replace(".", "")
        m = re.match(r"(\d{1,2})(?::(\d{2}))?\s*(am|pm)?", t)
        if not m:
            return {"ok": False, "error": "I could not parse that time. Ask the caller to repeat it."}
        hour, minute, ampm = int(m.group(1)), int(m.group(2) or 0), m.group(3)
        if ampm == "pm" and hour != 12:
            hour += 12
        if ampm == "am" and hour == 12:
            hour = 0
        start = datetime(target.year, target.month, target.day, hour, minute, tzinfo=CHICAGO)
        end = start + timedelta(hours=1)
        event = (
            svc.events()
            .insert(
                calendarId=CALENDAR_ID,
                body={
                    "summary": f"{service} — {name}",
                    "description": f"Booked by Jennifer (voice). Customer: {name}, phone {phone}.",
                    "start": {"dateTime": start.isoformat(), "timeZone": "America/Chicago"},
                    "end": {"dateTime": end.isoformat(), "timeZone": "America/Chicago"},
                },
            )
            .execute()
        )
        return {"ok": True, "event_id": event.get("id"), "message": "Booked in the calendar."}

    @function_tool()
    async def log_to_sheet(
        self,
        context: RunContext,
        name: str,
        phone: str,
        request: str,
        summary: str,
        status: str,
    ) -> dict:
        """Log one row to the Glow Salon Customer Log sheet. Call exactly once per outcome.
        Args:
            name: customer name
            phone: customer phone
            request: what they asked for, e.g. Haircut Saturday 10am
            summary: one-line summary
            status: exactly one of: Booked, Needs the team, Enquiry
        """
        client = _sheets_client()
        if client is None:
            return {"ok": False, "error": "Sheet is not connected. Do not claim it was logged."}
        sheet = client.open_by_key(SHEET_ID)
        ws = sheet.worksheet("Log")
        today = datetime.now(CHICAGO).strftime("%Y-%m-%d")
        ws.append_row([today, name, phone, request, summary, status])
        return {"ok": True, "message": "Logged to the sheet."}

    @function_tool()
    async def send_booking_sms(
        self, context: RunContext, phone: str, message: str
    ) -> dict:
        """Send a booking confirmation SMS via TextBee, from your own phone. Only after a clear yes.
        Args:
            phone: recipient phone in full international format, e.g. +1 512 555 0100
            message: the confirmation text, short, with service, day, date, time
        """
        if not TEXTBEE_KEY or not TEXTBEE_DEVICE:
            return {"ok": False, "error": "TextBee is not connected. Do not claim a text was sent."}
        resp = requests.post(
            "https://api.textbee.dev/api/v1/gateway/send-sms",
            headers={"x-api-key": TEXTBEE_KEY, "Content-Type": "application/json"},
            json={"recipients": [phone], "deviceId": TEXTBEE_DEVICE, "message": message},
            timeout=20,
        )
        if resp.status_code == 200:
            return {"ok": True, "message": "SMS accepted by TextBee. Check the TextBee dashboard for Sent, then Delivered."}
        return {"ok": False, "error": f"TextBee returned {resp.status_code}: {resp.text[:200]}"}


server = AgentServer()


@server.rtc_session(agent_name="jennifer")
async def entrypoint(ctx):
    session = AgentSession(
        stt=inference.STT(model="deepgram/nova-3", language="en-IN"),
        llm=inference.LLM(model="openai/gpt-4.1-mini"),
        tts=inference.TTS(model="cartesia/sonic-3", voice="f786b574-daa5-4673-aa0c-cbe3e8534c02"),
        vad=silero.VAD.load(),
    )
    await session.start(room=ctx.room, agent=Jennifer())
    await session.generate_reply(
        instructions="Greet the caller with: Hi, this is Jennifer at Glow Salon. How can I help?"
    )


if __name__ == "__main__":
    cli.run_app(server)
