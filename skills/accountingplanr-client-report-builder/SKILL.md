---
name: accountingplanr-client-report-builder
description: Use this skill whenever internal financial or tax analysis needs to become a client-facing deliverable — a quarterly business review, an annual tax planning letter, or a pre-meeting prep brief for an accounting/tax firm client. Trigger on requests like "turn this financial analysis into something the client can understand", "write the quarterly review for this client", "draft the tax planning letter", or "prep me for tomorrow's client meeting". Do not use this for the underlying financial modeling, forecasting, or tax analysis itself — this skill only handles translating finished analysis into client-facing or meeting-ready communication.
---

# Client Report & Communication Builder

## When to use this skill

Use this skill to convert finished internal analysis (from bookkeeping,
FP&A, tax planning, or entity structuring work) into plain-English,
decision-ready client communication. Pair it with the Client Advisory &
Reporting Specialist agent persona for the surrounding advisory judgment
about tone, timing, and what to emphasize.

## How to use this skill

1. Identify the deliverable type and pull the matching template from
   `reference/templates.md`:
   - **Quarterly Business Review** — recurring client-facing performance update
   - **Annual Tax Planning Letter** — client-facing recommendation with a dollar-quantified ask
   - **Client Meeting Prep Brief** — internal-only, prepares the advisor before a client conversation
2. Translate every technical finding into plain English before it goes in
   the template. If a sentence needs an accounting or tax term the client
   hasn't been introduced to, either define it in one clause or cut it —
   never leave unexplained jargon in a client-facing deliverable.
3. Lead with the headline / bottom line, not the methodology. The client
   should be able to read the first two sentences and know what to do —
   the supporting detail comes after, not before.
4. Quantify every recommendation with an estimated dollar impact and a
   deadline. "Consider an S-corp election" is not actionable; "electing
   S-corp status by March 15 saves an estimated $9,700 this year" is.
5. For a polished final file, hand the completed markdown content to the
   `docx` skill (letter/memo output) or `pptx` skill (slide deck output) —
   this skill's job ends at producing accurate, well-organized content, not
   at file formatting.

## Output

Client-ready or meeting-ready markdown content in the matching template
format, with all technical analysis translated to plain English and every
recommendation tied to a quantified impact and a deadline.
