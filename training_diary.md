# AI & Voice Calling Agent — Daily Training & Development Diary (26 June 2026 – 20 July 2026)

**Trainee:** Harshdeep Singh Grewal

**Class & Roll No.:** D3 CSE (B2) | Branch Roll No. `2415113` | Univ. Roll No. `2435013`

**Institution:** Guru Nanak Dev Engineering College (GNDEC), Ludhiana

**Focus Area:** Artificial Intelligence, Conversational Voice Pipelines & Real-Time Telephony

**Project:** Real-Time AI Voice Calling Agent (`Jennifer` Salon Receptionist, `Alex Carter` Real Estate, `agent-punjabi.py` Admission Cell)

## Project Architecture Summary

This 4-week daily diary documents the end-to-end learning and engineering progression behind the **Real-Time AI Voice Calling Agent**—moving from conversational rule design in a text chatbot to a low-latency, streaming **WebRTC + SIP + VAD + ASR + LLM + TTS** voice receptionist connected to **Google Calendar**, **Google Sheets**, and **TextBee SMS**.

| Week | Core AI & Systems Focus | Key Deliverable / Milestone | 
| ----- | ----- | ----- | 
| **Week 1** (26 Jun – 04 Jul) | Conversational AI Design, Python `asyncio`, Botpress Persona & TextBee SMS | Validated salon persona, house rules, and SMS confirmation leg. | 
| **Week 2** (06 Jul – 11 Jul) | WebRTC, RTP/UDP, LiveKit SFU/SIP, Silero VAD & Deepgram Nova-3 Streaming ASR | Connected live PSTN number (`+1 646 357 5088`) to streaming speech recognition. | 
| **Week 3** (13 Jul – 18 Jul) | Transformer LLMs (`GPT-4.1-mini`), Tool Calling, Calendar/Sheets APIs & Cartesia TTS | Built 5 ordered `@function_tool` handlers, date/time parsers, and *Jacqueline* voice polish. | 
| **Week 4** (20 Jul) | Multi-Domain (`Alex Carter`), Multilingual (`agent-punjabi.py`), Testing & Scale | Adapted engine to Punjabi/Gurmukhi and audited proven vs. pending tests. | 

## Week 1: Conversational AI Foundations, Prompt Design & Chatbot Prototyping

### Day 1 — Friday, 26 June 2026 (Problem Discovery & Conversational AI Overview)

* **What I Learnt:** Why small service businesses (salons, med spas, realtors, college admission cells) lose after-hours customers to unanswered calls and voicemail, and how agentic LLM workflows differ from rigid rule-based IVR trees.

* **What I Did:** Scoped the project requirements: answer a live phone call, check real calendar availability, book a slot, log the outcome, and text an SMS confirmation—with zero fabricated slots.

* **Challenges Faced & How I Overcame Them:** Jumping straight to live voice makes debugging expensive and hard to trace. Decided on a two-stage build: debug the persona and business rules in text chat first, then migrate to real-time voice.

### Day 2 — Saturday, 27 June 2026 (Python `asyncio` & Environment Isolation)

* **What I Learnt:** Asynchronous Python event loops (`asyncio`), virtual environment dependency pinning (`requirements.txt`), and `.env` secret isolation using `python-dotenv`.

* **What I Did:** Initialized the `jennifer-voice` Python workspace, configured `.venv`, and structured `.env` placeholders for LiveKit, Google service accounts, and TextBee keys.

* **Challenges Faced & How I Overcame Them:** Synchronous blocking calls freeze audio streams in voice applications. Adopted `async def` tool patterns and `asyncio` non-blocking I/O from day one.

### Day 3 — Sunday, 28 June 2026 (Weekly Revision)

* **What I Learnt:** Consolidated notes on agentic AI vs. decision-tree bots and async Python patterns.

* **What I Did:** Reviewed system requirements and sketched the 5-step receptionist workflow.

* **Challenges Faced & How I Overcame Them:** —

### Day 4 — Monday, 29 June 2026 (Botpress Persona & Domain Knowledge Base)

* **What I Learnt:** How system prompts act as both behavioral guardrails and lightweight domain knowledge bases for small-business receptionists.

* **What I Did:** Authored the Glow Salon persona (`jennifer-salon-bot-final-prompt.md`) with exact service pricing (`$35–$180`), `Tue–Sat 9am–7pm` `America/Chicago` hours, and the 15% first-timer offer rule.

* **Challenges Faced & How I Overcame Them:** The bot initially told users to "call back during business hours" when asked about late-evening calls. Added an explicit rule: *she IS the after-hours desk* and must never deflect callers to daytime hours.

### Day 5 — Tuesday, 30 June 2026 (Conversational Memory & Anti-Repetition Rules)

* **What I Learnt:** Why repeating questions or asking multiple questions in one turn breaks user trust in conversational AI.

* **What I Did:** Refined the prompt rules: remember name, service, and timing across turns; ask only one question at a time; never mention the 15% discount more than once.

* **Challenges Faced & How I Overcame Them:** Testing showed the bot occasionally re-asked for the customer's name after checking availability. Added explicit state-tracking instructions in the prompt and verified across multi-turn test transcripts.

### Day 6 — Wednesday, 01 July 2026 (Botpress `AutonomousNode` & State Management)

* **What I Learnt:** How `AutonomousNode` manages variables, tool invocations, and human-handoff fallbacks on free vs. paid Botpress tiers.

* **What I Did:** Wired `check_availability` and `create_event` actions inside Botpress and documented free-plan notification-based handoff behavior (email/WhatsApp alerts instead of live takeover).

* **Challenges Faced & How I Overcame Them:** Attaching a user variable to `AutonomousNode`'s own Variables list triggered a duplicate-name error that blocked the entire node. Removed the duplicate registration and documented it as a permanent workflow rule.

### Day 7 — Thursday, 02 July 2026 (TextBee SMS Gateway Integration)

* **What I Learnt:** RESTful webhook/API integration using `requests.post`, E.164 international phone formatting (`+1...`), and explicit SMS consent rules to avoid spam.

* **What I Did:** Connected the TextBee Android SMS gateway (`https://api.textbee.dev/api/v1/gateway/send-sms`) and verified end-to-end SMS delivery to a real handset.

* **Challenges Faced & How I Overcame Them:** Early requests failed silently when non-E.164 numbers or missing headers were sent. Enforced strict E.164 formatting, `x-api-key` headers, a 20-second timeout, and explicit `HTTP 200` status verification.

### Day 8 — Friday, 03 July 2026 (Custom Web Chat Interface & Watchdog Testing)

* **What I Learnt:** White-label web widget embedding, watchdog timers, and client-side reconnection handling.

* **What I Did:** Built the custom Glow Salon chat interface (`jennifer-chat-glow-salon`) with a 30-second watchdog and auto-reconnect logic.

* **Challenges Faced & How I Overcame Them:** Discovered that in the "Chat unavailable" state, the auto-retry button failed to recover the session; documented the single-refresh workaround honestly in the project defect log.

### Day 9 — Saturday, 04 July 2026 (No-Code Limits & Decision to Migrate to Python)

* **What I Learnt:** Trade-offs between no-code visual builders (fast prototyping) and Python code (deterministic error handling, logging, and testing).

* **What I Did:** Audited the Botpress Google Sheets `Append Values` integration and found the `Glow Salon — Customer Log` sheet was still header-only with zero rows written.

* **Challenges Faced & How I Overcame Them:** No-code card failures offered minimal stack-trace visibility. Decided to build the production voice agent directly in Python (`LiveKit Agents` + `gspread`) for complete control over API calls and error states.

## Week 2: Real-Time Voice Transport, Telephony, VAD & Streaming ASR

### Day 10 — Sunday, 05 July 2026 (Weekly Revision)

* **What I Learnt:** Consolidated conversational UX rules and lessons from the Botpress prototype.

* **What I Did:** Prepared the transition plan from text chat to real-time Python voice architecture.

* **Challenges Faced & How I Overcame Them:** —

### Day 11 — Monday, 06 July 2026 (WebRTC, RTP over UDP & Latency Budgets)

* **What I Learnt:** Why voice requires a sub-200 ms one-way latency budget, how **RTP over UDP** prioritizes timeliness over TCP retransmission, and how **RTCP** reports jitter and packet loss.

* **What I Did:** Designed the 10-layer real-time voice stack and mapped out the latency budget across network transit, SFU forwarding, VAD, ASR, LLM, and TTS.

* **Challenges Faced & How I Overcame Them:** Understanding why lost packets shouldn't be re-sent in voice. Modeled how TCP retransmission stalls cause audible stutters, whereas UDP drops produce barely noticeable gaps.

### Day 12 — Tuesday, 07 July 2026 (LiveKit SFU & NAT Traversal: ICE, STUN, TURN)

* **What I Learnt:** How a **Selective Forwarding Unit (SFU)** forwards RTP packets without decoding/mixing audio, and how **ICE** negotiates direct, **STUN**, and **TURN** relay paths across strict NAT firewalls.

* **What I Did:** Provisioned the LiveKit Cloud Build project (`wss://alex-realestate-ht7u45a6.livekit.cloud`) and studied room isolation (`AgentSession` per caller).

* **Challenges Faced & How I Overcame Them:** Callers on mobile data or college firewalls block direct peer-to-peer UDP. Verified LiveKit Cloud's managed TURN fallback so calls connect reliably behind strict NATs.

### Day 13 — Wednesday, 08 July 2026 (PSTN, SIP Signalling & Inbound Dispatch Rules)

* **What I Learnt:** Separation of **SIP** call signalling (`INVITE`, `200 OK`, `ACK`, `BYE`, `SDP`) from **RTP** media, and how LiveKit Telephony bridges PSTN phone numbers into WebRTC rooms.

* **What I Did:** Provisioned the live US number (`+1 646 357 5088`, ID `PN_PPN_JvoPMbWm6qDK`) and configured `dispatch-rule.json` (`jennifer-inbound`, `roomPrefix: "call-"`, `agentName: "jennifer"`).

* **Challenges Faced & How I Overcame Them:** Inbound calls initially rang with no agent joining the room. Traced the mismatch to an unregistered worker name and aligned `agent_name="jennifer"` in `@server.rtc_session` with `dispatch-rule.json`.

### Day 14 — Thursday, 09 July 2026 (Voice Activity Detection with Silero VAD)

* **What I Learnt:** How neural **Silero VAD** separates speech from background noise/breathing on CPU, and why **turn-detection** models outperform naive silence timers.

* **What I Did:** Integrated `silero.VAD.load()` and `livekit-plugins-turn-detector` into the `AgentSession` pipeline.

* **Challenges Faced & How I Overcame Them:** Fixed-duration silence timers cut off callers mid-thought ("I want a haircut on... um..."). Switched to neural turn detection and verified separate caller/agent audio tracks prevent self-echo loops.

### Day 15 — Friday, 10 July 2026 (Streaming ASR with Deepgram Nova-3)

* **What I Learnt:** Acoustic + language model decoding in **Deepgram Nova-3**, why streaming partial transcripts enable sub-second responses, and why locale selection (`en-IN`) matters for Indian English accents.

* **What I Did:** Configured `inference.STT(model="deepgram/nova-3", language="en-IN")` inside `agent.py` and tested real-time partial transcript updates.

* **Challenges Faced & How I Overcame Them:** Rapidly spoken dates ("fourteenth" vs. "fortieth") and 12-hour times ("ten") can be misheard by any ASR. Added a mandatory spoken repeat-back confirmation step before calling `create_event`.

### Day 16 — Saturday, 11 July 2026 (Console Voice Testing & Audio Track Isolation)

* **What I Learnt:** LiveKit's `dev` console mode (`python agent.py dev`) for rapid local microphone testing before incurring PSTN minutes.

* **What I Did:** Ran end-to-end spoken conversations in console mode, verifying VAD triggers, streaming ASR accuracy, and echo cancellation.

* **Challenges Faced & How I Overcame Them:** Initial speaker feedback caused brief false triggers on laptop mic testing. Verified LiveKit's separate track routing and WebRTC echo cancellation resolved self-triggering.

## Week 3: Transformer LLMs, Tool Calling, Google APIs & Neural TTS

### Day 17 — Sunday, 12 July 2026 (Weekly Revision)

* **What I Learnt:** Reviewed WebRTC/SIP signalling, Silero VAD turn-taking, and Deepgram Nova-3 streaming ASR notes.

* **What I Did:** Prepared Google Cloud service-account credentials and calendar/sheet IDs for Week 3 tool integration.

* **Challenges Faced & How I Overcame Them:** —

### Day 18 — Monday, 13 July 2026 (Transformer LLMs & Latency-Driven Model Selection)

* **What I Learnt:** How Transformer self-attention (`Attention Is All You Need`) tracks mid-sentence caller corrections ("Saturday—no, Sunday") across turns, and why **GPT-4.1-mini** fits a sub-second voice latency budget better than larger, slower models.

* **What I Did:** Wired `inference.LLM(model="openai/gpt-4.1-mini")` and injected a dynamic `America/Chicago` today/tomorrow date note at session startup.

* **Challenges Faced & How I Overcame Them:** Without a runtime date note, the LLM had to guess what "tomorrow" or "next Saturday" meant relative to its training cutoff. Injecting the live Chicago date at session start eliminated relative-date hallucinations.

### Day 19 — Tuesday, 14 July 2026 (Voice-First Prompt Engineering)

* **What I Learnt:** Why written chatbot formatting (bulleted lists, markdown, long paragraphs) sounds robotic and causes callers to hang up when read aloud by TTS.

* **What I Did:** Rewrote `JENNIFER_VOICE_INSTRUCTIONS` specifically for speech: short turns, contractions, natural commas/pauses, no lists/markdown aloud, and one question at a time.

* **Challenges Faced & How I Overcame Them:** The LLM occasionally summarized multiple available slots as a numbered list. Added an explicit negative constraint ("never read a list aloud; offer two or three real slots conversationally").

### Day 20 — Wednesday, 15 July 2026 (Deterministic Date/Time Parsers & Tool Ordering)

* **What I Learnt:** Defense-in-depth for AI agents: never trust an LLM to parse dates or confirm actions without deterministic Python validation.

* **What I Did:** Implemented `_parse_day` (supporting `YYYY-MM-DD`, `today`, `tomorrow`, month-day strings with year rollover, and weekdays) and the 12h/24h time regex parser inside `create_event`.

* **Challenges Faced & How I Overcame Them:** Edge cases like `12am` vs. `12pm` and past-month rollover ("Nov 14" when it's December) broke naive string parsing. Added explicit 12-hour conversion rules, year-rollover checks, and `None` error returns so the agent asks the caller to repeat rather than guessing.

### Day 21 — Thursday, 16 July 2026 (Google Calendar & Google Sheets API Integration)

* **What I Learnt:** Google Service Account OAuth2 authentication (`_calendar_service`, `_sheets_client`), `freebusy().query()`, `events().insert()`, and `gspread` sheet operations.

* **What I Did:** Built `check_availability`, `create_event`, and `log_to_sheet` with explicit offline fallback messages so the agent never invents slots if an API is disconnected.

* **Challenges Faced & How I Overcame Them:** `gspread` threw permission errors when opening the Customer Log sheet by key even though the `spreadsheets` scope was set. Discovered `open_by_key` uses Google Drive operations under the hood, and fixed it by adding the `https://www.googleapis.com/auth/drive` scope.

### Day 22 — Friday, 17 July 2026 (Neural TTS with Cartesia Sonic-3 & Voice Selection)

* **What I Learnt:** Concatenative vs. parametric vs. streaming neural TTS (`Cartesia Sonic-3`), barge-in interruption handling, and how vocal warmth affects caller retention.

* **What I Did:** Tested voice *Katie* first, then evaluated and switched to **Jacqueline** (`9626c31c-bec5-4cca-baa8-f8ba9e84c8bc`) for warmer, more natural phone delivery.

* **Challenges Faced & How I Overcame Them:** Voice *Katie* sounded slightly flat during booking confirmations. Listening on a real handset rather than laptop speakers revealed that *Jacqueline* sounded noticeably warmer and more human.

### Day 23 — Saturday, 18 July 2026 (Graceful Call Termination & Live PSTN Call Test)

* **What I Learnt:** Why immediate `session.shutdown()` cuts off the agent's final goodbye mid-sentence over SIP/PSTN audio buffers.

* **What I Did:** Built the `end_call` tool with an async `4.0`-second sleep before `context.session.shutdown()`, launched `python agent.py start`, and tested a live call to `+1 646 357 5088`.

* **Challenges Faced & How I Overcame Them:** Early test hangups cut off "Thank you, see you Saturday" before the audio finished streaming to the caller's phone. Adding the 4-second delay let the goodbye finish naturally before disconnecting.

## Week 4: Multi-Domain Design, Punjabi Adaptation & System Audit

### Day 24 — Sunday, 19 July 2026 (Weekly Revision & Real-Estate Design: `Alex Carter`)

* **What I Learnt:** How separating voice infrastructure from prompts/sheets enables rapid multi-industry re-skinning.

* **What I Did:** Designed **Alex Carter** (Carter Estates, Dallas) using `alex-carter-real-estate-bot-final-prompt.md` and `Carter Estates — Customer Log`, adding a `Listings` tab as the source of truth so Sold/Under Contract properties are never booked.

* **Challenges Faced & How I Overcame Them:** Preventing the agent from promising viewings on sold listings. Enforced a two-step check in the design: verify `Listings` status first, then check Calendar availability.

### Day 25 — Monday, 20 July 2026 (Punjabi Adaptation, Verification Audit & Scale Modeling)

* **What I Learnt:** Multilingual STT/TTS adaptation (`language="pa"` in Deepgram Nova-3 & Cartesia Sonic-3), Gurmukhi script locking in LLM prompts, open-weight scaling bottlenecks (`VRAM → UDP/TURN → STT → SIP`), and honest test-evidence auditing.

* **What I Did:** Built and tested `agent-punjabi.py` (18 KB) with the fixed Gurmukhi greeting (`ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ, ਮੈਂ ਜੈਨੀਫ਼ਰ ਹਾਂ, ਗਲੋ ਸੈਲੂਨ ਤੋਂ। ਮੈਂ ਤੁਹਾਡੀ ਕੀ ਮਦਦ ਕਰ ਸਕਦੀ ਹਾਂ?`), passed `python3 -m py_compile`, modeled 1–50 concurrent call tiers, and audited proven vs. pending items (double-booking lock, `GOOGLE_CALENDAR_ID` `.env` check, and publishing the Punjabi conversation set—still unpublished while the live line runs in English).

* **Challenges Faced & How I Overcame Them:** LLMs naturally default to replying in English if a caller mixes English words into Punjabi. Added the strict `LANGUAGE — PUNJABI ONLY` Gurmukhi-lock prompt block; tested Punjabi behavior while keeping the live phone line in English until the college admission-cell deployment is published (targeted before **31 December 2026**), and flagged the double-booking race condition (`T11`) as an open fix.

## Final Summary

* **Core Achievement:** Designed and built a working, phone-first AI receptionist pipeline (`agent.py` + `agent-punjabi.py` + `Alex Carter` design + `Botpress` prototype) grounded in real Calendar, Sheets, and SMS integrations.

* **Next Engineering Steps:** Complete the single-run Calendar + Sheet + SMS end-to-end proof (`T4–T6`), add a booking lock inside `create_event` (`T11`), deploy 24/7 via `lk agent deploy`, and publish the tested Punjabi conversation set for the GNDEC Admission Cell before **31 December 2026**.