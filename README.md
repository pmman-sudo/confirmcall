# ☎️ ConfirmCall

### AI-powered appointment confirmation and no-show reduction for service businesses

> Google Calendar → CALL-E Voice Agent → Structured Decision → Calendar Writeback → Dashboard

ConfirmCall is an AI appointment confirmation agent that helps appointment-based businesses reduce no-shows, save staff time, and capture customer intent automatically.

Instead of employees manually calling customers before every appointment, ConfirmCall reads upcoming appointments from Google Calendar, prepares a personalized confirmation conversation, processes the customer's response, converts it into a structured outcome, and writes the result back to the calendar when running in live mode.

---

## 🚀 Why ConfirmCall?

Appointment no-shows create a simple but expensive problem.

Businesses such as:

- Salons
- Consultants
- Repair services
- Tutors
- Service providers
- Other appointment-based businesses

often spend hours manually contacting customers to determine whether they still plan to attend.

When those calls are not made, businesses may discover a cancellation only after the appointment slot has already been wasted.

ConfirmCall turns this manual process into an automated workflow.

Instead of:

```text
Appointment created
        ↓
Staff remembers to call
        ↓
Customer responds
        ↓
Staff manually records response
        ↓
Calendar updated
```

ConfirmCall provides:

```text
Appointment created
        ↓
Google Calendar
        ↓
ConfirmCall
        ↓
CALL-E Voice Agent
        ↓
Customer response
        ↓
Structured decision
        ↓
Google Calendar updated (live mode)
        ↓
Dashboard reflects result
```

---

# ✨ Core Features

## 📅 Google Calendar Integration

ConfirmCall uses Google Calendar as both its appointment source and operational system of record.

It can:

- Authenticate through Google OAuth 2.0.
- Read upcoming calendar events.
- Identify ConfirmCall-enabled appointments.
- Extract customer and appointment metadata.
- Determine current appointment status.
- Update appointment outcomes in live mode.
- Store CALL-E call IDs.
- Store requested reschedule times.
- Update event titles with visual status indicators.
- Preserve existing Calendar descriptions and unrelated custom fields when updating ConfirmCall metadata.

Example ConfirmCall Calendar metadata:

```text
CONFIRMCALL=true
CUSTOMER_NAME=Alice Demo
CUSTOMER_PHONE=+12025550123
SERVICE=Haircut Appointment
STATUS=pending
```

After processing:

```text
CONFIRMCALL=true
CUSTOMER_NAME=Clara Demo
CUSTOMER_PHONE=+12025550123
SERVICE=Service Visit
STATUS=reschedule_requested
REQUESTED_TIME=Monday at 2:00 PM
CALL_ID=demo-call-clara
```

ConfirmCall updates its own metadata without unnecessarily deleting unrelated event descriptions or custom fields.

---

## ☎️ CALL-E Voice Agent Integration

ConfirmCall integrates with the CALL-E Python SDK.

The CALL-E service layer can:

- Construct personalized appointment confirmation tasks.
- Create CALL-E calls.
- Provide structured result schemas.
- Attach event metadata.
- Use idempotency keys.
- Wait for the completed call.
- Retrieve structured results.
- Convert those results into ConfirmCall decisions.

Example task:

```text
You are ConfirmCall, an appointment confirmation assistant.

Speak with the customer about their upcoming appointment.

Politely ask whether they will attend.

If they cannot attend, determine whether they want to cancel
or request another time.

Do not promise that a requested new time is confirmed.

Return one structured outcome:

confirmed
cancelled
reschedule_requested
no_answer
unknown
```

---

## 🧠 Structured Decision Engine

CALL-E results are converted into standardized appointment states.

ConfirmCall supports:

| Outcome | Meaning |
|---|---|
| ✅ Confirmed | Customer intends to attend |
| ❌ Cancelled | Customer cancelled |
| 🟡 Reschedule Requested | Customer wants another time |
| ⚪ No Answer | Customer could not be reached |
| 🔴 Needs Human | Result requires manual review |
| ⏳ Pending | Appointment has not been processed |

The decision engine intentionally separates conversation understanding from business actions.

That means additional communication providers could be integrated later without changing the underlying decision logic.

---

## 🔁 Rescheduling Without Over-Promising

A customer may request another appointment time during the conversation.

ConfirmCall records that request but deliberately does **not** promise the slot is available.

Example:

```text
Customer:

"Can I move it to Monday at 2 PM?"

ConfirmCall result:

reschedule_requested

Requested time:

Monday at 2:00 PM
```

In live mode, the request is written back to Google Calendar for review.

This keeps the AI useful without allowing it to make scheduling commitments it cannot verify.

---

# 🖥️ ConfirmCall Dashboard

ConfirmCall includes a Streamlit dashboard providing an operational view of upcoming appointments.

The dashboard displays:

- Total appointments.
- Confirmed appointments.
- Cancellations.
- Pending appointments.
- Appointments requiring action.
- Requested reschedule times.
- Confirmation rate.
- Estimated revenue protected.
- Individual appointment statuses.

Example:

```text
☎️ ConfirmCall

AI Appointment Confirmation Agent

Appointments   Confirmed   Cancelled   Pending   Needs Action

     4              2          1          0           1
```

---

## 💰 Business Impact Metrics

The dashboard converts technical results into business-facing metrics.

Examples include:

```text
Appointments Protected

2

Estimated Revenue Protected

$200

Confirmation Rate

50%
```

Revenue protection is clearly labeled as a demo estimate based on a configurable average appointment value.

---

# 🎬 Repeatable Demo Mode

ConfirmCall includes a repeatable demo workflow designed for testing and demonstrations.

Three demo appointments represent different real-world outcomes:

| Customer | Scenario |
|---|---|
| Alice Demo | Confirms appointment |
| Brian Demo | Cancels appointment |
| Clara Demo | Requests rescheduling |

### Before ConfirmCall

```text
Alice Demo    ⏳ Pending
Brian Demo    ⏳ Pending
Clara Demo    ⏳ Pending
```

Click:

```text
☎️ Run ConfirmCall
```

### After ConfirmCall

```text
Alice Demo

✅ Confirmed

Brian Demo

❌ Cancelled

Clara Demo

🟡 Reschedule Requested

Requested Time: Monday at 2:00 PM
```

Demo behavior depends on the application mode:

- Connected-calendar dry-run mode simulates CALL-E outcomes without writing those results to Google Calendar.
- Connected-calendar live mode uses actual CALL-E outcomes and updates Google Calendar.
- Public demo mode uses fictional in-memory appointments and does not modify a user's Google Calendar.

The dashboard also provides:

```text
🔄 Reset Demo
```

Reset behavior depends on the mode:

- Public demo: restores fictional in-memory appointments.
- Connected-calendar live mode: resets matching demo appointments in Google Calendar.
- Connected-calendar dry-run mode: reset is disabled to prevent accidental modifications to real Calendar events.

---

# 🏗️ Architecture

```mermaid
flowchart TD

    A[Google Calendar] --> B[Calendar Scanner]

    B --> C[Appointment Parser]

    C --> D[ConfirmCall Orchestrator]

    D --> E[CALL-E Voice Agent]

    E --> F[Structured Result]

    F --> G[Decision Engine]

    G --> H[Calendar Writeback]

    H --> I[Streamlit Dashboard]

    F --> J{Outcome}

    J -->|Confirmed| K[✅ Confirmed]

    J -->|Cancelled| L[❌ Cancelled]

    J -->|Reschedule| M[🟡 Reschedule Request]

    J -->|No Answer| N[⚪ Follow Up]

    J -->|Unknown| O[🔴 Human Review]
```

---

# 🔄 End-to-End Workflow

## 1. Appointment Detection

ConfirmCall scans upcoming Google Calendar events.

Only events containing:

```text
CONFIRMCALL=true
```

are processed.

---

## 2. Appointment Parsing

Calendar metadata is transformed into an internal `Appointment` model containing:

```python
event_id

customer_name

customer_phone

service_name

start_time

status

requested_time

call_id
```

---

## 3. CALL-E Task Generation

ConfirmCall generates a personalized voice-agent task using:

```python
build_call_task(appointment)
```

The conversation includes:

- Customer name.
- Service.
- Appointment date.
- Appointment time.
- Confirmation request.
- Cancellation handling.
- Rescheduling instructions.

---

## 4. Structured Result

CALL-E is configured to return:

```json
{
  "outcome": "confirmed",
  "requested_time": "",
  "customer_notes": "Customer confirmed attendance."
}
```

Supported values:

```text
confirmed

cancelled

reschedule_requested

no_answer

unknown
```

---

## 5. Decision Engine

The structured result passes through:

```python
apply_call_result()
```

which converts the result into a standardized appointment status.

---

## 6. Calendar Writeback

In live mode, Google Calendar is updated automatically.

Examples:

```text
✅ Haircut Appointment
```

```text
❌ Consultation
```

```text
🟡 Service Visit
```

ConfirmCall updates appointment metadata while preserving unrelated Calendar description content.

In dry-run mode, appointment processing does not write results back to Google Calendar.

---

## 7. Dashboard Update

The Streamlit application reloads appointment data and displays the latest state.

This creates a closed operational loop:

```text
Calendar

   ↓

Conversation

   ↓

Decision

   ↓

Calendar (live mode)

   ↓

Dashboard
```

---

# 🔐 Duplicate Call Protection

ConfirmCall uses idempotency keys when creating CALL-E calls.

The key is generated from:

```text
confirmcall:<event_id>:<appointment_time>
```

Example:

```text
confirmcall:abc123:2026-09-13T10:00:00+01:00
```

This helps prevent the same appointment from accidentally creating duplicate calls.

ConfirmCall also checks appointment status and skips appointments that have already been processed.

---

# 🧪 Automated Testing

ConfirmCall uses `pytest` and currently has **18 passing automated tests**.

The test suite covers:

- Google Calendar event parsing.
- Appointment metadata handling.
- Preservation of existing Calendar descriptions and custom fields.
- Prevention of duplicate ConfirmCall metadata.
- Calendar update and demo reset behavior.
- CALL-E task generation.
- Structured appointment decision handling.
- Dry-run protection against Calendar writeback.
- Live-mode Calendar writeback behavior.
- Human-review handling after processing failures.

Current test files:

```text
tests/test_app.py

tests/test_calendar_service.py

tests/test_calle_service.py

tests/test_decision.py
```

Run:

```powershell
python -m pytest -v
```

Latest verified result:

```text
18 passed
```

The tests use mocks and simulated results where appropriate. They do not initiate real outbound calls or modify real Google Calendar events.

---

# 🛡️ Safe Demo / Live Mode Separation

ConfirmCall supports separate dry-run and live processing modes.

The current configuration is:

```python
DRY_RUN = True
```

## Connected-calendar dry-run mode

When `DRY_RUN=True`:

```text
Real Google Calendar read
        ↓
Real appointment parser
        ↓
Simulated CALL-E result
        ↓
Real decision engine
        ↓
In-memory appointment state update
        ↓
No Google Calendar writeback
```

- Upcoming appointments are read from Google Calendar.
- CALL-E outcomes are simulated.
- The real decision engine processes simulated outcomes.
- Calendar events are not modified by appointment processing.
- Simulated results are not persisted to Google Calendar.

If processing fails, the appointment is marked for human review in memory without Calendar writeback.

## Live mode

When `DRY_RUN=False`:

```text
Real Google Calendar read
        ↓
Real appointment parser
        ↓
Real CALL-E conversation
        ↓
Structured result
        ↓
Real decision engine
        ↓
Google Calendar writeback
        ↓
Dashboard update
```

- Real CALL-E calls are initiated.
- Structured call outcomes are processed.
- Google Calendar is updated with the resulting appointment status.
- Processing failures attempt to mark appointments for human review.

## Public demo mode

The public demo uses fictional in-memory appointments and simulated outcomes.

It does not require access to a user's Google Calendar or initiate real CALL-E calls.

## Reset behavior

The dashboard's Reset Demo action behaves differently depending on the mode:

- Public demo: resets fictional in-memory appointments.
- Connected-calendar live mode: resets matching demo appointments in Google Calendar.
- Connected-calendar dry-run mode: reset is disabled to prevent accidental Calendar modifications.

**Important:** `DRY_RUN=True` protects appointment processing from Calendar writeback. The standalone `reset_demo_appointments()` function itself performs real Calendar updates, so it must only be used in the intended connected-calendar live reset workflow.

This separation allows ConfirmCall to demonstrate its workflow without accidentally initiating calls or modifying connected Calendar events.

---

# ☎️ Live CALL-E Support

ConfirmCall includes a production CALL-E adapter built around:

```python
CalleClient
```

and the verified SDK workflow:

```python
client.calls.create_and_wait(...)
```

The service layer supports:

- Recipient normalization.
- Personalized task generation.
- Structured result schemas.
- Metadata.
- Deterministic idempotency keys.
- Status polling.
- Completed-call retrieval.
- Structured result extraction.
- Call ID persistence.

A dedicated live-call harness is also included:

```text
live_call_test.py
```

It requires explicit confirmation before initiating a call.

> Live calls must use an authorized phone number in a CALL-E-supported calling region.

## ✅ Live Runtime Validation

ConfirmCall was also validated with **real outbound CALL-E calls** through the CALL-E CLI/OAuth path using an authorized recipient in a supported US region.

Observed live behavior:

```text
CALL-E plan created              ✅
Outbound call task created       ✅
Phone rang                       ✅
Call connected                   ✅
Voice agent spoke                ✅
Structured runtime result        ✅
Call ID returned                 ✅
No-answer/incomplete handling    ✅
```

The live recipient did not provide a final appointment decision during the validation attempts. ConfirmCall therefore did **not** claim a confirmation, cancellation, or reschedule that was never obtained.

Instead, CALL-E returned an incomplete/no-answer style result, demonstrating the safe-failure behavior expected from the workflow.

The full confirmed, cancelled, and reschedule-requested business flow is demonstrated in `DRY_RUN=True` mode, where CALL-E outcomes are simulated and Google Calendar writeback is skipped during appointment processing.

No live recipient phone number, name, credentials, confirmation token, or raw call identifier is committed to this repository.

---

# 🔧 CALL-E SDK Exploration

During development, the installed CALL-E SDK was inspected to verify the exact API contract rather than relying on assumptions.

Confirmed CALL-E call methods include:

```text
create

create_and_wait

get

list_events

wait_for_result
```

The application uses the verified `create_and_wait()` workflow.

The SDK normalizes:

```python
{
    "phone": "..."
}
```

into the recipient structure required by CALL-E.

---

# 📂 Project Structure

```text
confirmcall/
│
├── app.py
│
├── live_call_test.py
│
├── seed_demo_events.py
│
├── test_calendar.py
│
├── test_calle.py
│
├── test_writeback.py
│
├── requirements.txt
│
├── README.md
│
├── .env.example
│
├── .gitignore
│
├── models/
│   ├── __init__.py
│   └── appointment.py
│
├── services/
│   ├── __init__.py
│   ├── calendar_service.py
│   ├── calle_service.py
│   └── decision_service.py
│
├── dashboard/
│   └── dashboard.py
│
└── tests/
    ├── __init__.py
    ├── test_app.py
    ├── test_calendar_service.py
    ├── test_calle_service.py
    └── test_decision.py
```

---

# 🛠️ Technology Stack

### Backend

- Python 3.12
- CALL-E Python SDK
- Google Calendar API
- Google OAuth 2.0

### Frontend

- Streamlit
- Pandas

### Testing

- Pytest
- unittest.mock

### Configuration

- python-dotenv

### Development

- Git
- GitHub
- PowerShell
- VS Code

---

# ⚙️ Installation

Clone the repository:

```bash
git clone https://github.com/pmman-sudo/confirmcall.git

cd confirmcall
```

Create a virtual environment:

### Windows

```powershell
python -m venv .venv

.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

---

# 🔑 Environment Variables

Copy:

```text
.env.example
```

to:

```text
.env
```

Configure:

```env
CALLE_API_KEY=your_calle_api_key_here

CALLE_TEST_PHONE=your_authorized_test_number_here

CALLE_REGION=

CALLE_LOCALE=
```

Never commit `.env`.

---

# 📅 Google Calendar Setup

## 1. Create a Google Cloud Project

Create a project in Google Cloud Console.

---

## 2. Enable Google Calendar API

Enable:

```text
Google Calendar API
```

---

## 3. Configure Google OAuth

Create an OAuth Desktop Application.

Download the OAuth credentials file.

Rename it:

```text
credentials.json
```

Place it in the project root.

---

## 4. First Authentication

Run:

```powershell
python test_calendar.py
```

A browser window opens for Google authorization.

After successful authentication:

```text
token.json
```

is generated automatically.

---

# ▶️ Running ConfirmCall

## Run the CLI Workflow

```powershell
python app.py
```

---

## Run the Dashboard

```powershell
python -m streamlit run dashboard\dashboard.py
```

Then visit:

```text
http://localhost:8501
```

---

# 🌱 Seed Demo Appointments

Create the demo appointments:

```powershell
python seed_demo_events.py
```

This creates:

```text
Alice Demo

Brian Demo

Clara Demo
```

in Google Calendar.

---

# 🔄 Reset Demo Appointments

The dashboard provides:

```text
🔄 Reset Demo
```

This restores matching demo appointments to:

```text
STATUS=pending
```

and removes previous:

```text
REQUESTED_TIME

CALL_ID
```

values.

**Note:** In connected-calendar live mode, this action modifies real Google Calendar events. It is disabled in connected-calendar dry-run mode. Public demo resets only modify fictional in-memory appointments.

---

# ☎️ Run ConfirmCall

From the dashboard:

```text
☎️ Run ConfirmCall
```

ConfirmCall scans pending appointments and processes each one.

Already processed appointments are automatically skipped.

In connected-calendar dry-run mode, processing uses simulated CALL-E results without Calendar writeback.

In live mode, ConfirmCall initiates real CALL-E calls and updates Calendar with the resulting decisions.

---

# 🧪 Run Tests

```powershell
python -m pytest -v
```

Latest verified result:

```text
18 passed
```

---

# 🔒 Security

Sensitive credentials are excluded through `.gitignore`.

The following files must never be committed:

```text
.env

credentials.json

token.json
```

ConfirmCall includes:

```text
.env.example
```

containing placeholders only.

All demo customer information is fictional. Real live-test recipient details are kept private and are never committed to the repository.

Live calls should only be made to authorized recipients, with appropriate consent and compliance with applicable calling and data-protection requirements.

---

# 💡 Design Decisions

## Google Calendar as the Operational Database

Rather than requiring a business to immediately adopt another CRM, ConfirmCall works directly with a tool many small businesses already understand.

## Human-in-the-Loop Rescheduling

ConfirmCall records requested times instead of automatically promising that a replacement slot exists.

This keeps businesses in control.

## Structured Voice Results

The phone conversation is converted into machine-readable operational data rather than remaining only as a transcript.

## Provider Separation

CALL-E integration, Calendar integration, and decision logic are separated into independent services.

This makes the application easier to extend and test.

## Idempotent Calling

Calls use deterministic idempotency keys to reduce accidental duplicate outreach.

## Safe Processing

Dry-run and live processing are separated to prevent simulated outcomes from modifying real Calendar events.

Calendar description merging also protects unrelated appointment notes and custom metadata during ConfirmCall updates.

---

# 📈 Potential Business Model

ConfirmCall could evolve into a SaaS product for appointment-based businesses.

Possible plans could eventually be based on:

- Monthly appointment volume.
- Number of business locations.
- Call volume.
- Team members.
- Integrations.
- Analytics.
- Automated rescheduling.

Potential customer segments include:

```text
Salons

Barbers

Consultants

Home-service providers

Repair businesses

Tutors

Professional services

Appointment-based SMBs
```

---

# 🛣️ Roadmap

## Phase 1 — Hackathon MVP

- [x] Google Calendar authentication
- [x] Calendar event scanning
- [x] Appointment metadata parsing
- [x] Appointment domain model
- [x] CALL-E SDK integration
- [x] Structured result schema
- [x] Confirmation handling
- [x] Cancellation handling
- [x] Reschedule-request handling
- [x] No-answer handling
- [x] Human escalation
- [x] Calendar writeback
- [x] CALL-ID persistence
- [x] Requested-time persistence
- [x] Duplicate-processing protection
- [x] Idempotency support
- [x] Streamlit dashboard
- [x] Demo reset workflow
- [x] Business metrics
- [x] 18 automated tests
- [x] Dry-run Calendar writeback protection
- [x] Calendar description and custom metadata preservation
- [x] Live-call test harness
- [x] Authorized supported-region CALL-E live runtime validation
- [x] Real call connection and structured runtime result validation
- [x] Contribution pull request submitted to CALL-E (#515)
- [ ] Directly feed a successful live human appointment decision into the Calendar writeback path

---

## Phase 2 — Smarter Scheduling

Planned:

- Calendar availability checking.
- Automatic slot suggestions.
- Business-hours validation.
- Conflict detection.
- Confirmed rescheduling.

---

## Phase 3 — Multi-Channel Follow-Up

Potential integrations:

- SMS.
- Email.
- WhatsApp.
- CRM systems.

---

## Phase 4 — Business Platform

Future capabilities:

- Multi-business accounts.
- Team dashboards.
- Configurable conversation scripts.
- Appointment analytics.
- No-show analytics.
- Custom appointment values.
- Scheduled calling windows.
- Retry policies.
- Webhook processing.
- Multi-calendar support.
- Role-based access control.

---

# 🏆 Hackathon

ConfirmCall was built for:

## CALL-E: Your Code Is Calling

The challenge is centered on building AI agents that move beyond text and use phone calls to complete real-world tasks.

ConfirmCall focuses on one specific business problem:

> **Reducing appointment no-shows by turning real customer conversations into structured operational actions.**

Rather than stopping after the AI call, ConfirmCall closes the loop by updating the business's existing calendar automatically in live mode.

Submission contribution:

- **CALL-E PR #515:** https://github.com/CALLE-AI/awesome-phone-call-agents/pull/515

---

# 🎯 Why ConfirmCall Matters

The value is not simply:

> "AI can make a phone call."

The value is:

```text
AI discovers an operational task

        ↓

AI performs the conversation

        ↓

AI understands the customer's decision

        ↓

AI converts it into structured data

        ↓

AI updates the business workflow
```

That moves the system from an AI caller toward an **AI operations agent**.

---

# 🚧 Current Status

### Working

```text
✅ Google Calendar OAuth
✅ Appointment discovery
✅ Calendar parsing
✅ Appointment state model
✅ CALL-E SDK integration
✅ CALL-E CLI/OAuth live runtime path
✅ CALL-E authentication
✅ CALL-E task generation
✅ Structured CALL-E result schema
✅ Real outbound CALL-E call execution
✅ Real call ringing and connection
✅ Structured live runtime result retrieval
✅ No-answer / incomplete-call handling
✅ Decision engine
✅ Calendar writeback in live mode
✅ Requested-time persistence
✅ Call-ID persistence
✅ Duplicate-processing prevention
✅ Deterministic idempotency
✅ Streamlit dashboard
✅ Business-impact metrics
✅ Demo reset workflow
✅ Dashboard-triggered automation
✅ Dry-run Calendar writeback protection
✅ Calendar description and custom metadata preservation
✅ 18 automated tests
✅ Live-call test harness
✅ CALL-E contribution PR #515
```

### Production follow-up

```text
⏳ Connect a successful live human confirm/cancel/reschedule result directly into the Calendar writeback path
⏳ Add conflict-aware automatic rescheduling
⏳ Add production monitoring and webhook-based processing
```

---

# 🌍 Vision

ConfirmCall can become an AI front desk for small service businesses.

A business owner should not need to spend hours every week asking:

> "Are you still coming tomorrow?"

Their calendar should be able to handle that operational work for them.

ConfirmCall's long-term vision is simple:

> **Every appointment should be able to confirm itself.**

---

# 👨‍💻 Built With

**CALL-E × Python × Google Calendar × Streamlit**

Built for the **CALL-E: Your Code Is Calling Hackathon**.

---