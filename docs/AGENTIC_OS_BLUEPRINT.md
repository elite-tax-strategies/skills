# Elite Tax Strategies — AI Agentic OS Blueprint

**Version:** 0.1 (draft for review)
**Owner:** Doug (doug@elitetaxstrategies.net)
**Status:** Awaiting review — nothing in this document is built yet. This is the plan.

---

## 1. Executive Summary

This blueprint describes an "Agentic Operating System" for Elite Tax Strategies: a set of
AI agents, each responsible for a slice of the firm's manual work, coordinated through the
tools the firm already uses. The design goal is simple:

> **Agents do the manual work. Humans make the decisions.**

Every agent operates under an explicit **human-in-the-loop (HITL) autonomy tier**. Agents
never send client-facing communication, never move money, and never give tax advice on
their own. They prepare, draft, enrich, summarize, chase, and file — and they route every
consequential action to a human approval checkpoint (Slack approval message or Gmail
draft) before it leaves the building.

The system is built on three things you already have:

1. **Connected tools** — Gmail, Google Calendar, Google Drive, Slack, HubSpot, Attio,
   Apollo, QuickBooks Online, Airtable, Notion, ClickUp, Box, Fireflies, Zoom, Read AI,
   Twilio, Canva, Gamma, n8n, and Zapier are already wired into this workspace via MCP.
2. **This repository** — a fork of Anthropic's skills repo. Each agent's playbook lives
   here as a version-controlled **skill** (a folder with a `SKILL.md`), so agent behavior
   is reviewable, editable, and auditable like code.
3. **Claude agents + n8n** — Claude sessions (interactive and scheduled) do the judgment
   work; n8n handles deterministic, always-on plumbing (webhooks, timed triggers,
   approval-wait steps).

---

## 2. Design Principles

1. **Human-in-the-loop by default.** Every action is classified into an autonomy tier
   (Section 4). Anything client-facing, financial, or advisory requires explicit human
   approval. Autonomy is *earned* — an action class only moves to a lower-supervision
   tier after weeks of clean approvals, and only when you decide to move it.
2. **Draft, don't send.** The default output of an agent is a *draft*: a Gmail draft, a
   Slack message awaiting a ✅, an unsent invoice, a document in a review folder. Humans
   convert drafts into actions.
3. **One system of record per domain.** Agents read widely but write to exactly one
   system per domain (CRM, projects, finance, documents). Decision needed — see §8.
4. **Everything is auditable.** Every agent action (what it did, why, what it touched,
   who approved) is logged to an Action Log table. If it isn't logged, it didn't happen.
5. **Least privilege.** Each agent gets only the connectors its job requires. The billing
   agent can't touch the CRM; the marketing agent can't see client tax documents.
6. **Professional-responsibility guardrails.** This is a tax firm. Nothing that could
   constitute tax advice, a position taken on a return, engagement pricing, or an IRS
   communication is ever agent-autonomous. Those are **human-only** (Tier 3), always.
7. **PII discipline.** Client SSNs, EINs, financials, and return data stay in the
   document vault (Drive/Box) and the finance system. Agents reference documents by link,
   never paste sensitive contents into CRM notes, Slack, or marketing tools.
8. **Kill switch.** All scheduled agents can be paused from one place (a single "Agents
   enabled" flag every automation checks before running).

---

## 3. Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        HUMAN LAYER (Doug + team)                 │
│   Slack approvals · Gmail draft review · Weekly ops digest       │
│   Escalation queue · Kill switch                                 │
└────────────────────────────▲────────────────────────────────────┘
                             │ approvals / decisions / exceptions
┌────────────────────────────┴────────────────────────────────────┐
│                      ORCHESTRATION LAYER                         │
│  Claude agents (this repo's skills = their playbooks)            │
│  · Scheduled sessions (daily/weekly routines)                    │
│  · On-demand sessions (Doug asks for something)                  │
│  n8n workflows (deterministic plumbing)                          │
│  · Webhook triggers (new lead, form fill, payment)               │
│  · Wait-for-approval gates · retries · error alerts              │
└────────────────────────────▲────────────────────────────────────┘
                             │ MCP connectors (already connected)
┌────────────────────────────┴────────────────────────────────────┐
│                        SYSTEMS OF RECORD                         │
│  CRM: HubSpot or Attio (pick one — §8)                           │
│  Finance: QuickBooks Online                                      │
│  Docs/Vault: Google Drive (or Box) with locked folder structure  │
│  Projects: ClickUp, Notion, or Airtable (pick one — §8)          │
│  Comms: Gmail + Google Calendar + Slack + Twilio                 │
│  Meetings: Zoom/Fireflies/Read AI transcripts                    │
│  Outbound: Apollo (prospecting) · Canva/Gamma (content)          │
│  Ops data: Airtable (Action Log + Approval Queue)                │
└─────────────────────────────────────────────────────────────────┘
```

**Where the "OS" actually lives:**

- **This repo** holds one skill per agent (e.g. `skills/lead-intake-agent/SKILL.md`).
  A skill defines the agent's job, its allowed tools, its autonomy tier per action, its
  output templates, and its escalation rules. Changing an agent's behavior = editing a
  markdown file and reviewing the diff.
- **Scheduled Claude sessions** run the recurring agents (e.g. "every weekday at 7am,
  run the Inbox Triage playbook").
- **n8n** handles event-driven triggers and the approval-gate mechanics that need to run
  24/7 regardless of whether a Claude session is open.
- **Airtable** holds two small operational tables: the **Approval Queue** (pending
  human decisions) and the **Action Log** (immutable record of everything agents did).

---

## 4. Human-in-the-Loop Model (the heart of this system)

Every action an agent can take is classified into one of three tiers. The tier is written
into the agent's skill file, so it's explicit and version-controlled.

### Tier 1 — Autonomous (agent acts, logs, and reports)
Low-risk, reversible, internal-only work. No approval needed; everything is logged and
summarized in the weekly digest.

Examples: enriching a lead record, transcribing/summarizing a meeting, labeling and
filing inbound email, creating internal tasks, assembling a document checklist, drafting
*internal* notes, generating first-draft content saved to a drafts folder, reading
QuickBooks reports.

### Tier 2 — Approve-then-act (agent prepares, human approves, agent executes)
Anything client-facing or externally visible, and anything financial that isn't advisory.

Examples: sending any email to a client or prospect (agent creates a **Gmail draft**;
human sends), sending an invoice or payment link, publishing content, adding a prospect
to an Apollo sequence, sending an SMS reminder via Twilio, scheduling/rescheduling client
meetings, updating a client-visible document.

**Mechanics:** the agent posts an approval card to a dedicated Slack channel
(`#agent-approvals`) with: what it wants to do, the full draft content, why, and links.
A ✅ reaction (or reply "approve") releases the action via n8n; ❌ or "revise: …" sends it
back to the agent with feedback. Every approval/rejection is written to the Action Log.
For email specifically, the fallback is even simpler: drafts sit in Gmail and you hit send
yourself.

### Tier 3 — Human-only (agent may research and brief, never act)
The professional core of the firm. Agents can prepare briefing material but the human
performs the action entirely.

Examples: tax advice or strategy recommendations delivered to a client, positions on
returns, anything filed with or sent to the IRS/state agencies, engagement pricing and
proposals (agent drafts, human owns the conversation), hiring/firing vendors, signing
anything, deleting client data.

### Escalation rules (apply to all tiers)
An agent must stop and escalate to a human when:
- It is uncertain (its own confidence is low, data conflicts, or the situation is novel).
- A client expresses frustration, mentions the IRS/audit/penalty, or asks for advice.
- Money, deadlines, or legal exposure are involved beyond its tier.
- It would need to touch a system it isn't authorized for.

Escalations land in `#agent-escalations` with full context, and create a task assigned to
the responsible human.

---

## 5. The Agent Roster

Eight agents, grouped by function. Each becomes one skill folder in this repo. Autonomy
tiers are noted per capability.

### Front Office

**A1. Lead Intake & Enrichment Agent**
Trigger: new lead (web form, referral email, Apollo capture) → n8n webhook.
- Enrich lead from Apollo (company, role, size, industry) — *Tier 1*
- Create/update CRM record, dedupe, score against your ideal-client profile — *Tier 1*
- Draft a personalized first-touch email → Gmail draft — *Tier 2*
- Propose discovery-call times from your calendar — *Tier 2*
- Flag high-value leads immediately in Slack — *Tier 1*

**A2. Scheduling & Follow-Up Agent**
Trigger: daily 7am run + calendar/email events.
- Monitor for unanswered outreach; draft polite follow-ups on a cadence — *Tier 2*
- Send meeting reminders and prep notes to you the morning of — *Tier 1*
- Draft reschedule proposals when conflicts appear — *Tier 2*
- No-show recovery: draft the "sorry we missed each other" email — *Tier 2*

**A3. Meeting Intelligence Agent**
Trigger: new Fireflies/Zoom/Read AI transcript.
- Summarize the meeting: decisions, action items, client facts, red flags — *Tier 1*
- Update CRM record with structured notes (no sensitive figures) — *Tier 1*
- Create follow-up tasks in the PM tool with owners and due dates — *Tier 1*
- Draft the client recap email → Gmail draft — *Tier 2*
- Anything resembling advice in the recap gets flagged for human wording — *Tier 3*

### Client Delivery

**A4. Client Onboarding & Document Collection Agent**
Trigger: engagement signed (CRM stage change).
- Build the client folder structure in the document vault — *Tier 1*
- Generate the document-request checklist for the engagement type — *Tier 1*
- Draft document-request and chase emails (polite, escalating cadence) — *Tier 2*
- Track received vs. outstanding docs; weekly status board — *Tier 1*
- Verify docs are complete/legible and file them correctly — *Tier 1*

**A5. Tax Research & Plan Drafting Agent** (the highest-leverage, highest-guardrail one)
Trigger: on-demand, when you start a plan for a client.
- Assemble the client fact pattern from CRM, meeting notes, and vault docs — *Tier 1*
- Research candidate strategies and produce a *briefing memo with citations to primary
  sources* for your review — *Tier 1 (internal document only)*
- Draft the client-facing plan document from **your approved strategy selections**, using
  the firm's template and the repo's docx/pdf skills — *Tier 2 (draft only)*
- **It never selects strategies for a client, never states advice as final, and nothing
  it writes goes to a client without your line-by-line review — Tier 3 boundary.**

### Operations & Finance

**A6. Billing & AR Agent**
Trigger: weekly run + engagement milestones.
- Prepare invoices in QuickBooks from engagement terms — *Tier 2 (you approve before
  sending)*
- Draft AR reminder emails on an aging-based cadence (7/21/45 days) — *Tier 2*
- Weekly cash position, AR aging, and P&L snapshot to Slack — *Tier 1*
- Flag anomalies (duplicate payments, unusual expenses) — *Tier 1*

**A7. Practice Operations Agent**
Trigger: daily 7am + Friday wrap-up.
- Inbox triage: label, prioritize, summarize what needs you today — *Tier 1*
- Daily briefing: today's meetings, deadlines, waiting-on-client items, approvals
  pending — *Tier 1*
- Deadline sentinel: tracks filing/extension deadlines per client and raises alarms with
  increasing urgency — *Tier 1 (alarms), Tier 2 (client reminder emails)*
- Weekly ops digest: everything the agents did, approval stats, exceptions — *Tier 1*

### Growth

**A8. Marketing & Content Agent**
Trigger: weekly content calendar + on-demand.
- Draft newsletter/LinkedIn content from approved topics (never client-specific facts) —
  *Tier 1 (drafting), Tier 2 (publishing)*
- Produce branded assets via Canva/Gamma using firm brand guidelines — *Tier 1*
- Maintain the prospecting list in Apollo; propose (never launch) sequences — *Tier 2*
- Monthly marketing performance summary — *Tier 1*

---

## 6. What a Day Looks Like (once Phase 2 is live)

- **7:00am** — Practice Ops Agent posts your daily briefing to Slack: 3 meetings, 2
  deadlines in 10 days, 4 clients owe documents, 5 approvals waiting.
- **7:05am** — You scan `#agent-approvals`: ✅ three follow-up emails, ✅ one invoice,
  ✏️ "revise: soften the tone" on a chase email. Total time: 4 minutes.
- **9:30am** — Discovery call ends. By 9:45 the Meeting Intelligence Agent has filed
  structured notes to the CRM, created 3 tasks, and left a recap draft in your Gmail.
- **11:00am** — A new lead hits the website form. By 11:02 it's enriched, scored,
  deduped, in the CRM, and a personalized first-touch draft is waiting for your ✅.
- **2:00pm** — You start a tax plan. The Research Agent hands you a fact-pattern summary
  and a cited strategy briefing memo. You pick the strategies; it drafts the plan doc.
- **4:30pm** — Billing Agent has this week's invoices staged in QuickBooks for approval.
- **Friday 4pm** — Weekly digest: 61 agent actions, 22 approvals (21 approved, 1
  revised), 0 escalations, AR down $8,400, 2 leads became discovery calls.

---

## 7. Implementation Roadmap

### Phase 0 — Foundations (Week 1)
- Decide systems of record (§8 decisions).
- Create Airtable **Action Log** + **Approval Queue** base; create `#agent-approvals`
  and `#agent-escalations` Slack channels.
- Lock the client-vault folder structure and naming convention.
- Add `skills/agent-os-core/` to this repo: shared conventions every agent skill
  imports — autonomy tiers, logging format, escalation protocol, PII rules, kill switch.

### Phase 1 — Read-only trust building (Weeks 2–3)
Ship agents that only read, summarize, and brief: **A7 Practice Ops** (daily briefing,
inbox triage) and **A3 Meeting Intelligence** (summaries + CRM notes). Zero external
output. Goal: you learn to trust the accuracy; we tune the playbooks.

### Phase 2 — Draft-for-approval (Weeks 4–6)
Turn on Tier 2 across **A1 Lead Intake**, **A2 Follow-Up**, and **A4 Document
Collection**, plus n8n approval-gate plumbing. Every external artifact is a draft you
approve. Goal: measure approval rate — >90% approved-without-edit means the playbooks
are calibrated.

### Phase 3 — Finance + Delivery (Weeks 7–9)
**A6 Billing & AR** (invoice staging, AR chase drafts) and **A5 Research & Plan
Drafting** (briefing memos, plan drafts from your strategy selections).

### Phase 4 — Growth + graduation (Week 10+)
**A8 Marketing**. Review three months of Action Log data and *deliberately* graduate
specific high-volume, high-approval-rate action classes (e.g. routine document-chase
emails) from Tier 2 to Tier 1 — one class at a time, reversible, your call.

Each phase ends with a review: approval stats, error cases, time saved, and a go/no-go
on the next phase.

---

## 8. Decisions Needed From You (before Phase 0)

You have overlapping tools connected. Agents need exactly one system of record each:

1. **CRM of record:** HubSpot or Attio? (Both are connected. Whichever you pick, the
   other gets disconnected from agent write access.)
2. **Project/task tool of record:** ClickUp, Notion, or Airtable?
3. **Document vault of record:** Google Drive or Box?
4. **Who besides you can approve?** Just Doug, or are there team members with approval
   rights for specific agents (e.g. an admin approving document-chase emails)?
5. **Client communication channels:** Email only, or is SMS (Twilio) in scope for
   reminders?
6. **Engagement types & templates:** the top 2–3 service packages (e.g. tax plan,
   ongoing advisory, prep) so onboarding checklists and plan templates match reality.

---

## 9. Governance, Security & Compliance

- **Audit trail:** every agent action writes an Action Log row: timestamp, agent, action
  class, tier, systems touched, links to artifacts, approver (if Tier 2), outcome.
- **PII rules (hard-coded into every skill):** SSNs/EINs/account numbers never appear in
  Slack, CRM notes, task titles, or marketing tools. Documents are referenced by vault
  link. Agents never move client documents out of the vault.
- **Professional responsibility:** Tier 3 boundaries (advice, IRS communication,
  pricing, signatures) are non-negotiable and encoded in `agent-os-core`. This aligns
  with Circular 230 practitioner-responsibility expectations — the human practitioner
  reviews and owns all advice. (Confirm specifics with your compliance counsel.)
- **Kill switch:** one flag (Airtable field) checked by every scheduled run and n8n
  workflow. Flip it and all agents stand down; drafts remain, nothing sends.
- **Access review:** quarterly check of which agent has which connector.
- **KPIs to watch:** approval rate (target >90% unedited), escalation count, time-to-
  first-touch on new leads, AR days outstanding, document-collection cycle time, and
  your own hours spent on approvals (target: <30 min/day).

---

## 10. What Happens After You Approve This

1. You answer the six decisions in §8 (or we discuss them).
2. I build Phase 0 in this repo: `skills/agent-os-core/` plus the Airtable base and
   Slack channel scaffolding.
3. I write the first two agent skills (A7, A3) and set up their scheduled runs.
4. We run Phase 1 for two weeks and review together before anything external ships.

Nothing external-facing is built until you've signed off on this blueprint and the
Phase 0 decisions.
