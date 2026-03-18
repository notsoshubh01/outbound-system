firs# LinkedIn Outbound Automation System — Master Architecture
### Stack: Python + FastAPI + Supabase + Apify + Unipile + OpenAI/Anthropic
### IDE: Cursor / Antigravity
### Version: 1.0

---

## SYSTEM OVERVIEW

A fully automated LinkedIn outbound system with 7 specialised agents. Each agent has one job, reads from and writes to a central Supabase database, and never acts twice on the same lead. Scheduled agents run on cron. Event-driven agents trigger via Unipile webhooks.

**The outreach sequence:**
```
Prospecting → Enrichment → Research → Qualification → Outreach (like + connect) 
    → [WEBHOOK: connection accepted] → Writing Agent (signal-powered DM)
    → [WEBHOOK: no reply in 5 days] → Follow Up Agent
```

---

## PROJECT STRUCTURE

```
OUTBOUND/
├── system/
│   ├── main.py                  # FastAPI app + webhook listener entry point
│   ├── scheduler.py             # APScheduler cron jobs
│   ├── agents/
│   │   ├── prospecting.py       # Agent 1
│   │   ├── enrichment.py        # Agent 2
│   │   ├── research.py          # Agent 3
│   │   ├── qualification.py     # Agent 4
│   │   ├── outreach.py          # Agent 5
│   │   ├── writing.py           # Agent 6
│   │   └── followup.py          # Agent 7
│   ├── core/
│   │   ├── database.py          # Supabase client + all DB operations
│   │   ├── unipile.py           # Unipile API wrapper
│   │   ├── apify.py             # Apify client wrapper
│   │   ├── signals.py           # Signal dashboard query (pull top 5 signals)
│   │   └── rate_limiter.py      # Human-mimicking delay logic
│   ├── prompts/
│   │   ├── qualification.py     # ICP scoring prompt
│   │   ├── first_message.py     # DM writing prompt + framework
│   │   └── followup.py          # Follow-up writing prompt
│   ├── webhooks/
│   │   └── unipile_handler.py   # Webhook event router
│   ├── .env                     # All API keys
│   └── requirements.txt
├── docs/                        # Project documentation
├── directives/                  # LinkedIn specific SOPs
└── execution/                   # LinkedIn execution scripts
```

---

## ENVIRONMENT VARIABLES

```env
# Supabase
SUPABASE_URL=
SUPABASE_SERVICE_KEY=

# Unipile
UNIPILE_API_KEY=
UNIPILE_ACCOUNT_ID=         # Your LinkedIn account ID in Unipile
UNIPILE_WEBHOOK_SECRET=     # For verifying incoming webhooks

# Apify
APIFY_API_TOKEN=

# AI
OPENAI_API_KEY=
ANTHROPIC_API_KEY=

# Jina (for web research)
JINA_API_KEY=

# System
WEBHOOK_BASE_URL=           # Your Railway/Render public URL
PORT=8000
```

---

## SUPABASE SCHEMA

### Table: `leads`
*One row per prospect. The entire pipeline state lives here.*

```sql
CREATE TABLE leads (
  -- Identity
  id                        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  first_name                TEXT,
  last_name                 TEXT,
  full_name                 TEXT,
  linkedin_profile          TEXT UNIQUE,        -- Profile URL (dedup key)
  linkedin_provider_id      TEXT UNIQUE,        -- Unipile internal ID
  public_id                 TEXT,               -- LinkedIn public username
  email                     TEXT,
  email_verified            BOOLEAN,

  -- Company
  company_name              TEXT,
  company_website           TEXT,
  company_size              TEXT,               -- "51-200", "201-500" etc
  company_headcount_growth  TEXT,
  revenue                   TEXT,
  tech_stack                TEXT,
  funding                   TEXT,

  -- LinkedIn Profile Data (from Enrichment Agent)
  headline                  TEXT,
  linkedin_bio              TEXT,
  current_company_role      TEXT,               -- "Head of Corp Dev at Acme, 2 yrs"
  last_company_role         TEXT,
  other_previous_companies  TEXT,
  education                 TEXT,
  publications              TEXT,
  recommendations           TEXT,
  projects                  TEXT,
  is_premium                BOOLEAN,
  time_at_last_role         TEXT,
  hiring                    BOOLEAN,

  -- Research (from Research Agent)
  post_summary              TEXT,               -- Summary of last 10 posts
  personalization_points    TEXT,               -- Key hooks found in posts
  web_research_summary      TEXT,               -- Jina web research output
  linkedin_post_id_comment  TEXT,               -- Post ID to like/comment on

  -- Qualification (from Qualification Agent)
  lead_tier                 TEXT,               -- 'tier_1_whale' | 'tier_2_qualified' | 'tier_3_discard'
  qualification_reasoning   TEXT,               -- Why this tier was assigned
  icp_score                 INTEGER,            -- 0-100

  -- Outreach Tracking
  status                    TEXT DEFAULT 'raw', -- See status flow below
  dataset_name              TEXT,               -- Which prospecting run this came from
  invitation_sent_at        TIMESTAMPTZ,
  invitation_accepted_at    TIMESTAMPTZ,
  first_message_sent_at     TIMESTAMPTZ,
  first_message_text        TEXT,
  follow_up_sent_at         TIMESTAMPTZ,
  follow_up_text            TEXT,
  replied                   BOOLEAN DEFAULT FALSE,
  replied_at                TIMESTAMPTZ,
  ln_message_count          INTEGER DEFAULT 0,
  time_of_last_activity     TIMESTAMPTZ,

  -- Personalisation
  personalization_touchpoint TEXT,             -- The specific hook used in outreach
  writing_notes             TEXT,              -- Writing agent internal notes

  -- System
  created_at                TIMESTAMPTZ DEFAULT NOW(),
  updated_at                TIMESTAMPTZ DEFAULT NOW()
);

-- Index for fast status queries (every agent uses this)
CREATE INDEX idx_leads_status ON leads(status);
CREATE INDEX idx_leads_tier ON leads(lead_tier);
CREATE INDEX idx_leads_linkedin ON leads(linkedin_profile);
```

### Status Flow
```
raw → enriched → researched → qualified → disqualified
                                  ↓
                            outreach_queued
                                  ↓
                           comment_done (optional pre-warm step)
                                  ↓
                          connection_sent
                                  ↓
                          connection_accepted  ← Webhook trigger
                                  ↓
                             dm_sent
                                  ↓
                              replied  ← Webhook trigger
                                  ↓
                            follow_up_1_sent
                                  ↓
                            follow_up_2_sent
                                  ↓
                         closed_no_response | closed_in_conversation
```

### Table: `outreach_log`
*Append-only log of every action taken. Never delete rows.*

```sql
CREATE TABLE outreach_log (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  lead_id     UUID REFERENCES leads(id),
  action      TEXT,     -- 'connection_sent' | 'dm_sent' | 'comment_posted' | 'follow_up_sent'
  payload     JSONB,    -- Full message text or action details
  source      TEXT,     -- Which agent triggered this
  created_at  TIMESTAMPTZ DEFAULT NOW()
);
```

### Table: `daily_outreach_quota`
*Tracks daily send counts to enforce LinkedIn limits.*

```sql
CREATE TABLE daily_outreach_quota (
  date              DATE PRIMARY KEY,
  connections_sent  INTEGER DEFAULT 0,
  dms_sent          INTEGER DEFAULT 0,
  comments_posted   INTEGER DEFAULT 0
);
```

---

## RATE LIMITING & HUMAN MIMICRY

**Daily connection request limits:**
- Total per day: **30 connection requests**
- Night batch (IST 10:00 PM – 11:30 PM): **20 requests**
- Day batch (IST 11:00 AM – 12:30 PM): **10 requests**

**Between each action — randomised delay:**
```python
# core/rate_limiter.py

import random
import asyncio

async def human_delay(min_seconds=45, max_seconds=180):
    """Random delay between LinkedIn actions to mimic human behaviour."""
    delay = random.uniform(min_seconds, max_seconds)
    await asyncio.sleep(delay)

async def batch_delay():
    """Longer pause between batches of 5 actions."""
    delay = random.uniform(300, 600)  # 5-10 minute break
    await asyncio.sleep(delay)

NIGHT_BATCH_SIZE = 20   # IST 22:00
DAY_BATCH_SIZE = 10     # IST 11:00
MAX_DAILY_CONNECTIONS = 30
MAX_DAILY_DMS = 40
```

**Cron schedule:**
```python
# scheduler.py

scheduler.add_job(run_night_outreach_batch, 'cron', hour=16, minute=30, timezone='UTC')  # 22:00 IST
scheduler.add_job(run_day_outreach_batch,   'cron', hour=5,  minute=30, timezone='UTC')  # 11:00 IST
scheduler.add_job(run_prospecting,          'cron', day_of_week='mon', hour=1, minute=0, timezone='UTC')
scheduler.add_job(run_enrichment,           'cron', day_of_week='mon', hour=3, minute=0, timezone='UTC')
scheduler.add_job(run_research,             'cron', day_of_week='mon', hour=5, minute=0, timezone='UTC')
scheduler.add_job(run_qualification,        'cron', day_of_week='mon', hour=6, minute=0, timezone='UTC')
```

---

## AGENT 1 — PROSPECTING AGENT

**Trigger:** Monday cron (01:00 UTC)
**Input:** Apify actor configs
**Output:** Raw leads written to `leads` table

**Job:** Runs configured Apify actors to scrape LinkedIn profiles matching target ICPs. Deduplicates against existing leads before inserting.

**Apify Actors Used:**
```python
ACTOR_CONFIGS = [
    {
        "name": "boutique_ma_advisors",
        "actor_id": "ACTOR_ID_HERE",
        "input": {
            "searchUrl": "SALES_NAV_URL_HERE",
            "limitPerInit": 50
        }
    },
    {
        "name": "erp_implementation_partners",
        "actor_id": "ACTOR_ID_HERE",
        "input": {
            "searchUrl": "SALES_NAV_URL_HERE",
            "limitPerInit": 50
        }
    },
    {
        "name": "operating_partners",
        "actor_id": "ACTOR_ID_HERE",
        "input": {
            "searchUrl": "SALES_NAV_URL_HERE",
            "limitPerInit": 50
        }
    }
]
```

**Logic:**
```python
async def run(self):
    for config in ACTOR_CONFIGS:
        results = await self.apify.run_actor(config["actor_id"], config["input"])
        for lead in results:
            # Dedup check
            existing = await self.db.get_lead_by_linkedin_url(lead["linkedin_profile"])
            if existing:
                continue
            # Insert as raw
            await self.db.insert_lead({
                **lead,
                "status": "raw",
                "dataset_name": config["name"]
            })
```

---

## AGENT 2 — ENRICHMENT AGENT

**Trigger:** Monday cron (03:00 UTC) — runs after prospecting
**Input:** Leads with status = `raw`
**Output:** Full LinkedIn profile data written back to `leads`

**Job:** Uses Unipile's Profile API to pull the complete LinkedIn profile of each prospect. Also attempts to retrieve company revenue, tech stack, and headcount via enrichment.

**Unipile endpoints used:**
```
GET /api/v1/users/{provider_id}           → Full profile
GET /api/v1/users/{provider_id}/positions → Work history
GET /api/v1/users/{provider_id}/education → Education
```

**Fields populated:**
```python
enrichment_data = {
    "linkedin_provider_id": profile["provider_id"],
    "public_id": profile["public_id"],
    "headline": profile["headline"],
    "linkedin_bio": profile["summary"],
    "current_company_role": extract_current_role(profile["positions"]),
    "last_company_role": extract_last_role(profile["positions"]),
    "other_previous_companies": extract_other_companies(profile["positions"]),
    "education": extract_education(profile["education"]),
    "is_premium": profile["is_premium"],
    "recommendations": profile.get("recommendations_count"),
    "hiring": check_if_hiring(profile),
    "status": "enriched"
}
```

---

## AGENT 3 — RESEARCH AGENT

**Trigger:** Monday cron (05:00 UTC) — runs after enrichment
**Input:** Leads with status = `enriched`
**Output:** Post summaries + web research written to `leads`

**Job:** Two-part research on each prospect.

**Part A — LinkedIn Post Scraping (Unipile or Apify):**
```python
# Pull last 10 posts from prospect's LinkedIn
posts = await self.unipile.get_user_posts(provider_id, limit=10)

# GPT summarises posts and extracts personalisation hooks
summary = await self.ai.summarize_posts(posts, prospect_context)
# Returns: {summary, personalization_points, best_post_id_to_like}
```

**Part B — Web Research (Jina Reader):**
```python
# Search for latest news on prospect + company
search_query = f"{full_name} {company_name} latest news 2025"
web_results = await self.jina.search(search_query)

# Also fetch company website
company_info = await self.jina.read(company_website)

# GPT extracts any relevant signal or personalisation hook
web_summary = await self.ai.extract_research(web_results, company_info)
```

**GPT prompt — post summariser:**
```
You are a research analyst preparing a LinkedIn outreach brief.

Analyze these {N} recent LinkedIn posts from {full_name}, {headline} at {company_name}.

Extract:
1. Main themes they post about (2-3 topics)
2. Their communication style (formal/casual/thought-leader/practitioner)
3. Any specific opinions, frustrations, or insights they've expressed
4. Best personalisation hook — one specific thing from their posts that could open a conversation naturally
5. Best post ID to like before sending connection request (most recent relevant post)

Return JSON:
{
  "post_themes": ["theme1", "theme2"],
  "communication_style": "description",
  "key_opinions": ["opinion1", "opinion2"],
  "personalization_hook": "specific hook",
  "best_post_id": "post_id"
}

Posts: {POSTS_JSON}
```

---

## AGENT 4 — QUALIFICATION AGENT

**Trigger:** Monday cron (06:00 UTC) — runs after research
**Input:** Leads with status = `researched`
**Output:** Lead tier + ICP score written to `leads`

**Job:** Scores each lead against ICP and assigns a tier. Disqualified leads are never contacted.

**Tier definitions:**
```
Tier 1 — Whale:      Perfect ICP fit. High deal value. Outreach immediately.
Tier 2 — Qualified:  Good fit. Worth reaching out to.
Tier 3 — Discard:    Poor fit. Do not contact. Status → disqualified.
```

**ICP scoring criteria (adjust per niche):**
```python
ICP_CRITERIA = {
    "boutique_ma_advisory": {
        "ideal_titles": ["Managing Director", "Partner", "Director", "VP"],
        "ideal_company_size": ["11-50", "51-200"],
        "ideal_industries": ["Investment Banking", "Financial Services", "M&A Advisory"],
        "disqualify_if": ["Big 4", "Bulge Bracket Bank", "Fortune 500"],
        "tier_1_signals": ["recently hired corp dev", "just raised funding", "PE-backed"],
    },
    "erp_implementation": {
        "ideal_titles": ["Founder", "CEO", "Managing Director", "Sales Director"],
        "ideal_company_size": ["11-50", "51-200"],
        "ideal_industries": ["IT Services", "Software", "Business Consulting"],
        "disqualify_if": ["Individual contributor", "Student", "Freelancer"],
    },
    "operating_partners": {
        "ideal_titles": ["Operating Partner", "Venture Partner", "Executive in Residence"],
        "ideal_company_size": ["1-10", "11-50"],
        "disqualify_if": ["Large PE firm", "Corporate"],
    }
}
```

**GPT qualification prompt:**
```
You are a lead qualification specialist.

Score this prospect against our ICP and assign a tier.

OUR ICP:
- We sell: M&A signal intelligence — a weekly brief of 5-10 off-market M&A buying signals
- Ideal buyer: Boutique M&A advisors, ERP implementation partners, independent operating partners
- Ideal company: 5-50 employees, independent/boutique, NOT part of a large corporate
- Ideal title: Founder, Managing Director, Partner, Director
- Disqualify: Large corporates, individual contributors, students, unrelated industries

PROSPECT DATA:
Name: {full_name}
Headline: {headline}
Bio: {linkedin_bio}
Current Role: {current_company_role}
Last Role: {last_company_role}
Company: {company_name} ({company_size} employees)
Revenue: {revenue}
Tech Stack: {tech_stack}
Web Research: {web_research_summary}

Assign:
- tier_1_whale: Perfect fit, high urgency
- tier_2_qualified: Good fit, worth reaching out
- tier_3_discard: Poor fit, do not contact

Return JSON:
{
  "lead_tier": "tier_1_whale | tier_2_qualified | tier_3_discard",
  "icp_score": 0-100,
  "reasoning": "2 sentences explaining the tier assignment",
  "best_niche_match": "boutique_ma_advisory | erp_implementation | operating_partners | executive_search | transaction_services"
}
```

---

## AGENT 5 — OUTREACH AGENT

**Trigger:** Daily cron — Night batch 22:00 IST (16:30 UTC) + Day batch 11:00 IST (05:30 UTC)
**Input:** Leads with status = `qualified` (Tier 1 first, then Tier 2)
**Output:** LinkedIn connection request sent, status → `connection_sent`

**Job:** Executes the pre-connection LinkedIn actions in sequence, with human-mimicking delays between each action.

**Sequence per lead:**
```
1. Like prospect's best post (linkedin_post_id_comment)  → 30-90 sec delay
2. Send connection request (with or without note)        → mark status: connection_sent
3. Random delay before next lead (45-180 seconds)
4. Every 5 leads → longer break (5-10 minutes)
```

**Daily quota enforcement:**
```python
async def can_send_today(self, batch: str) -> bool:
    quota = await self.db.get_today_quota()
    if batch == "night" and quota["connections_sent"] >= 20:
        return False
    if batch == "day" and quota["connections_sent"] >= 30:
        return False
    return True
```

**Unipile — send connection request:**
```python
await self.unipile.send_connection_request(
    provider_id=lead["linkedin_provider_id"],
    message=None  # No note on connection request — gets accepted more
)
await self.db.update_lead(lead["id"], {
    "status": "connection_sent",
    "invitation_sent_at": datetime.utcnow()
})
await self.db.log_action(lead["id"], "connection_sent", {})
await self.db.increment_daily_quota("connections_sent")
```

**Lead prioritisation:**
```python
# Always process Tier 1 first, then Tier 2
leads = await self.db.get_leads_by_status("qualified", 
    order_by="icp_score DESC",  # Highest score first
    limit=batch_size
)
```

---

## AGENT 6 — WRITING AGENT

**Trigger:** Webhook — `connection_accepted` event from Unipile
**Input:** lead_id from webhook payload
**Output:** Personalised first DM sent via Unipile, status → `dm_sent`

**Job:** When a connection is accepted, immediately pull all research context + 5 most relevant signals from the signal dashboard, and write a hyper-personalised first DM.

**The signal integration (this is the core differentiator):**
```python
async def get_relevant_signals(self, lead: dict) -> list:
    """Pull 5 most relevant signals from signal dashboard for this prospect's niche."""
    niche = lead["best_niche_match"]
    signals = await self.signals.get_top_signals(
        niche=niche,
        limit=5,
        min_priority_score=30
    )
    return signals
```

**DM writing prompt:**
```
You are an expert B2B copywriter specialising in LinkedIn DMs that get replies.

ABOUT US:
We run a signal intelligence system that monitors LinkedIn, X/Twitter, SEC EDGAR filings,
and press wires in real time to surface off-market M&A buying signals — specifically:
corporate development hires, CFO appointments from elite institutions, strategic reviews,
PE-backed acquisitions, and funding rounds — before they hit the mainstream press.

We deliver a weekly brief of 5-10 ranked, outreach-ready signals to boutique M&A advisors,
ERP implementation partners, independent operating partners, executive search firms,
and transaction services firms.

OUR VALUE: Being first to a client conversation is everything in advisory. We surface signals
2-4 weeks before they become widely known.

PROSPECT CONTEXT:
Name: {first_name}
Role: {current_company_role}
Company: {company_name}
Bio summary: {linkedin_bio}
Post themes: {post_summary}
Personalisation hook: {personalization_hook}
Web research: {web_research_summary}
Niche match: {best_niche_match}

LIVE SIGNALS TO REFERENCE (pick the 2-3 most relevant):
{signals_formatted}

DM FRAMEWORK — Follow this structure exactly:

Line 1 (opener): Reference something SPECIFIC from their posts or background.
  - Not generic ("Great content!") — specific ("Your post on [X] raised something I track closely")
  - OR reference the signal directly ("Noticed [Company] just filed an 8-K on a definitive 
    agreement last Thursday — that's exactly the kind of signal our system surfaces first")

Line 2 (what we do): One sentence. Signal type + who it's for.

Line 3 (proof): Drop 2 live signals inline. Company name, what happened, when.
  Format: "[Company X] just hired their first Head of Corporate Development (3 days ago).
           [Company Y] filed an 8-K for a material definitive agreement yesterday."

Line 4 (soft CTA): Low-friction ask. Never "book a call" on first message.
  Use: "Happy to send over 3 more like this if useful."
  Or:  "Would a weekly brief of signals in [their sector] be worth a look?"

RULES:
- Maximum 120 words total
- Never mention pricing
- Never use "excited", "happy to connect", "hope this finds you well"
- Sound like a practitioner, not a vendor
- The signals must be REAL and from the last 7 days only

Return only the DM text. No subject line. No preamble.
```

**Send via Unipile:**
```python
await self.unipile.send_message(
    provider_id=lead["linkedin_provider_id"],
    message=dm_text
)
await self.db.update_lead(lead["id"], {
    "status": "dm_sent",
    "first_message_sent_at": datetime.utcnow(),
    "first_message_text": dm_text,
    "ln_message_count": 1
})
await self.db.log_action(lead["id"], "dm_sent", {"message": dm_text})
```

---

## AGENT 7 — FOLLOW UP AGENT

**Trigger:** Daily cron (07:00 UTC) — checks for leads needing follow-up
**Input:** Leads with status = `dm_sent` where first_message_sent_at < 5 days ago AND replied = FALSE
**Output:** Follow-up DM sent, status → `follow_up_1_sent`

**Job:** Sends one follow-up to leads who haven't replied to the first DM. Maximum 2 follow-ups total before closing.

**Follow-up timing:**
```
DM sent → Day 5 → Follow up 1
Follow up 1 → Day 7 → Follow up 2
Follow up 2 → no reply → status: closed_no_response
```

**Follow-up 1 prompt:**
```
Write a short LinkedIn follow-up DM (max 60 words).

Context:
- First message sent 5 days ago (see below)
- No reply received
- Do NOT summarise the first message
- DO drop one new signal they haven't seen
- End with the same soft CTA

First message: {first_message_text}
New signal to reference: {new_signal}
Prospect name: {first_name}

Return only the DM text.
```

---

## WEBHOOK HANDLER

**Endpoint:** `POST /webhooks/unipile`
**Purpose:** Receives real-time events from Unipile and routes to correct agent

```python
# webhooks/unipile_handler.py

@app.post("/webhooks/unipile")
async def handle_unipile_webhook(request: Request):
    payload = await request.json()
    
    # Verify signature
    verify_webhook_signature(request.headers, payload, UNIPILE_WEBHOOK_SECRET)
    
    event_type = payload.get("event")
    
    if event_type == "INVITATION_ACCEPTED":
        lead_id = await db.get_lead_by_provider_id(payload["provider_id"])
        await db.update_lead(lead_id, {
            "status": "connection_accepted",
            "invitation_accepted_at": datetime.utcnow()
        })
        # Trigger writing agent immediately
        await writing_agent.run(lead_id)

    elif event_type == "NEW_MESSAGE":
        lead_id = await db.get_lead_by_provider_id(payload["sender_provider_id"])
        await db.update_lead(lead_id, {
            "replied": True,
            "replied_at": datetime.utcnow(),
            "status": "replied"
        })
        await db.log_action(lead_id, "reply_received", {"message": payload["text"]})

    return {"status": "ok"}
```

**Unipile webhook events to subscribe to:**
```
INVITATION_ACCEPTED   → triggers Writing Agent
NEW_MESSAGE           → updates replied status
INVITATION_DECLINED   → marks lead as closed
```

---

## SIGNAL INTEGRATION

The Writing Agent pulls from the signal dashboard (built in the signal monitoring system layers 1-4).

```python
# core/signals.py

async def get_top_signals(niche: str, limit: int = 5, min_priority_score: int = 30):
    """
    Query Supabase signals table for top recent signals matching the prospect's niche.
    Returns formatted signal briefs ready to drop into DM.
    """
    signals = await supabase.table("signals") \
        .select("*") \
        .gte("priority_score", min_priority_score) \
        .gte("created_at", seven_days_ago) \
        .contains("relevant_niches", [niche]) \
        .order("priority_score", desc=True) \
        .limit(limit) \
        .execute()
    
    return format_signals_for_dm(signals.data)

def format_signals_for_dm(signals: list) -> str:
    """Format signals as a clean inline list for the DM prompt."""
    formatted = []
    for s in signals:
        days_ago = (datetime.utcnow() - s["created_at"]).days
        time_str = "today" if days_ago == 0 else f"{days_ago} days ago"
        formatted.append(
            f"• {s['company_name']} — {s['signal_type']} ({time_str}). "
            f"Outreach angle: {s['outreach_angle']}"
        )
    return "\n".join(formatted)
```

---

## DATABASE OPERATIONS REFERENCE

```python
# core/database.py — key methods

await db.get_leads_by_status(status, limit=None, order_by=None)
await db.get_lead_by_linkedin_url(url)
await db.get_lead_by_provider_id(provider_id)
await db.insert_lead(data: dict)
await db.update_lead(lead_id, data: dict)
await db.log_action(lead_id, action, payload)
await db.get_today_quota()
await db.increment_daily_quota(field)
await db.get_leads_needing_followup(days_since_dm=5)
```

---

## DEPLOYMENT — RAILWAY

```
railway init
railway add postgresql    # If using Railway Postgres instead of Supabase
railway deploy

# Environment: set all .env vars in Railway dashboard
# Always-on: FastAPI webhook listener runs 24/7
# Cron: APScheduler runs inside the same process
```

**Estimated Railway cost:** ~$5/month (Hobby plan, always-on)

---

## BUILD ORDER FOR CURSOR

Build in this exact sequence. Each phase is independently testable.

```
Phase 1 — Foundation
  [ ] Supabase schema (run SQL above)
  [ ] core/database.py — all DB methods
  [ ] FastAPI skeleton + /health endpoint
  [ ] .env setup + verify all API connections

Phase 2 — Data Pipeline
  [ ] core/apify.py wrapper
  [ ] agents/prospecting.py — test with 10 leads
  [ ] core/unipile.py wrapper
  [ ] agents/enrichment.py — test with 5 leads
  [ ] agents/research.py — test with 3 leads
  [ ] agents/qualification.py — test with 10 leads, verify tier assignment

Phase 3 — Outreach
  [ ] core/rate_limiter.py
  [ ] agents/outreach.py — test in sandbox with 1 lead
  [ ] scheduler.py — wire all cron jobs
  [ ] Verify daily_outreach_quota enforcement

Phase 4 — Webhook + Writing
  [ ] webhooks/unipile_handler.py
  [ ] Register webhook URL in Unipile dashboard
  [ ] core/signals.py — connect to signal dashboard
  [ ] agents/writing.py — test DM generation with real signals
  [ ] agents/followup.py

Phase 5 — Deploy
  [ ] Deploy to Railway
  [ ] End-to-end test with 5 real leads
  [ ] Monitor logs for first 48 hours
```

---

## N8N WORKFLOW MIGRATION NOTES

*Paste your N8N workflow JSON below each agent section as you migrate. The code builder will use it to preserve your exact logic.*

```
AGENT 1 — PROSPECTING:    [paste N8N workflow JSON here]
AGENT 2 — ENRICHMENT:     [paste N8N workflow JSON here]
AGENT 3 — RESEARCH:       [paste N8N workflow JSON here]
AGENT 4 — QUALIFICATION:  [paste N8N workflow JSON here]
AGENT 5 — OUTREACH:       [paste N8N workflow JSON here]
AGENT 6 — WRITING:        [paste N8N workflow JSON here]
AGENT 7 — FOLLOW UP:      [paste N8N workflow JSON here]
```

---

*Outbound System v1.0 — March 2026*
*Stack: Python + FastAPI + Supabase + Apify + Unipile + OpenAI/Anthropic + Jina*