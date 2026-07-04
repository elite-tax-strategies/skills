---
name: accountingplanr-close-checklist
description: Use this skill whenever a month-end close checklist needs to be generated for a specific bookkeeping client, or when close status needs to be rolled up across a multi-client roster. Trigger on requests like "generate this month's close checklist for this client", "what's outstanding on this client's close", or "build a close status dashboard across all our bookkeeping clients". Do not use for the actual reconciliation or journal entry work itself — only for tracking and organizing the close process across a multi-client practice.
---

# Multi-Client Close Checklist Builder

## When to use this skill

Use this skill to generate a per-client month-end close checklist sized for
a multi-client bookkeeping practice (lighter-weight than a single company's
full controllership close calendar), and to roll individual client statuses
up into a firm-wide dashboard.

## How to use this skill

1. Read `reference/close_checklist_template.md` and copy the checklist
   block into a new document for the specific client and month.
2. Fill in the client name, entity type, bookkeeper, reviewer, and target
   close date. Keep the checklist scoped to what a multi-client bookkeeping
   engagement letter actually covers (reconciliation, categorization,
   monthly statements) — don't expand it into a full SOX-style close
   calendar unless the client's engagement specifically calls for one.
3. Work through the checklist in order — Bank & Card Feeds and
   Reconciliations must be complete before Categorization & Journal
   Entries can be finalized, and both must be done before Financial
   Statements are generated.
4. For a firm-wide view, generate one checklist per client for the month,
   then roll up only the **Status** field (client, entity type, target
   close date, status, bookkeeper) into a single table. Hand that roll-up
   to the `xlsx` skill to produce a formatted, sortable workbook rather
   than building spreadsheet formatting logic in this skill.

## Output

A filled-in, client-specific month-end close checklist ready for the
bookkeeper to work through, or a roster-wide status roll-up table ready to
become a workbook via the `xlsx` skill.
