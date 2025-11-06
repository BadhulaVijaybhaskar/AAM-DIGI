Direct. Below is a complete, developer-ready UI specification for the Atom Autonomous Marketing (AAM) frontend.
It lists every screen you need, what appears on each, how it behaves, the user actions, validation and error handling, permission rules, and acceptance criteria. Use this as the canonical guide for your VS Code agent or frontend dev to implement the UI.

I keep language plain and implementation-oriented so it plugs directly into your Phase C HITL and later Marketplace work.

---

# Global UI requirements (applies to every screen)

* Layout: Next.js app, responsive grid. Desktop first (1024px+), mobile 375px supported.
* Auth: JWT session. Role-based access (viewer, reviewer, approver, ops, admin). Show/hide actions by role.
* Standard chrome: left nav, top bar (search + global actions), content area, right rail for context/details.
* Accessibility: keyboard nav, ARIA labels, color contrast AA.
* Logging: every user action sends `ui.action` event to analytics.
* Autosave: editable forms autosave draft to CRM every 10s.
* Offline: if network drops, queue local edits and surface “offline” banner.
* Error UI: one-line toast + inline field errors; persistent incident banner for system-wide failures.
* Export: CSV/JSON export on all lists.
* Timezone: show absolute timestamps and local timezone (Asia/Kolkata default).

---

# Screen list (high-level)

1. Global Dashboard (Home)
2. Campaigns List
3. Campaign Detail (timeline)
4. Proposal Inbox (HITL)
5. Proposal Detail / Editor
6. Approval Modal / Workflow
7. Execution Console (Queue & Rollback)
8. Daily Budget & Spend Control
9. Policy & Compliance Center
10. Analytics & Channel KPIs
11. Replan / Scenario Selector
12. Creatives Studio
13. Content Editor (SEO + Blog)
14. Email Funnel Designer
15. Connectors / Integrations Management
16. Marketplace / Add-on Manager
17. Users & Roles (RBAC)
18. Audit Trail / Activity Log
19. Alerts & Incidents
20. Testing & Simulation Console
21. Model Management (Predictive)
22. SLO & Monitoring Dashboard
23. Backup & Restore Console
24. Docs / Runbooks / Support

I now break down each screen in detail.

---

## 1. Global Dashboard (Home)

**Purpose:** Single-pane high-level health and quick actions for the day.

**Key panels:**

* Top KPI bar: Daily spend vs cap, leads today, CPL, returning users %, active campaigns.
* Health widget: AAM policy mode, service health (green/yellow/red), quick restart buttons for Ops roles.
* Recently updated proposals (list, 5 items).
* Top performing channel (sparkline + brief insight text).
* Alerts summary & urgent action CTA.
* Quick actions: Create campaign, Open Proposal Inbox, Set daily cap.

**Interactions:**

* Click KPI opens corresponding detailed screen.
* Health row links into Phase G incident playbook.

**Permissions:**

* All roles can view; only admin/ops see restart buttons.

**Acceptance:**

* Shows latest data within 5 minutes of server update; quick actions fire proper API calls.

---

## 2. Campaigns List

**Purpose:** Manage and browse campaigns.

**Columns / data:**

* Campaign name, phase, status (planned/running/paused/completed), start/end dates, monthly budget, spend YTD, leads, CPL, owner.

**Actions:**

* Create campaign (form modal) — sets campaign-level budget, channels, goals.
* Filter: status, channel, owner, date range, UTM.
* Bulk actions: Pause/Resume/Export.

**Behavior:**

* Row click → Campaign Detail.
* Inline quick-edit for status and budget (opens confirm modal showing budget impact).

**Validation:**

* Create form requires numeric budgets, future start date unless immediate. Validate budgets against remaining monthly cap.

**Acceptance:**

* CRUD works, list loads incrementally, filters work, bulk actions send batch requests and show per-item results.

---

## 3. Campaign Detail (timeline)

**Purpose:** Single-campaign view with timeline of proposals, executions, metrics and plan history.

**Sections:**

* Header: campaign name, status, budget summary, KPI badges.
* Timeline: chronological cards — proposal created, approved, executed, paused, replan events. Each card expands to details.
* Active plan snapshot: allocations (social, ads, SEO, email), expected leads, est cost.
* Live spend graph with drilldown (hourly, daily).
* Lead list for campaign (paginated).
* Quick switch between Primary / Reduced / Emergency plan history.

**Interactions:**

* Approve/rollback execution buttons for admin.
* Click timeline card → opens Proposal Detail in side panel.
* Export campaign report button (PDF/JSON).

**Acceptance:**

* Timeline matches events in CRM `agent_task_log`. Rollback triggers Execution Engine call and updates UI.

---

## 4. Proposal Inbox (HITL)

**Purpose:** Reviewer queue: list of AI-generated proposals awaiting action.

**Layout:**

* Left: filterable list (agent, type, required_approval_level, risk_score, created_at).
* Right: selected proposal preview (compact).
* Top: bulk actions, search box, sort by priority/risk.

**Proposal list item shows:**

* small creative thumbnail, title, agent, est_metrics (impr/clicks/leads), requested_amount, risk badge, required approval level.

**Interactions:**

* Click proposal → open Proposal Detail Editor (full).
* Multi-select → bulk approve/reject (if user role allows).
* Context menu → escalate, assign reviewer, add note.

**Behavior:**

* Auto-refresh when new proposals come. Real-time badge counts via pub/sub.

**Acceptance:**

* New proposals appear within 10s; filters and bulk actions operate with correct permissions.

---

## 5. Proposal Detail / Editor

**Purpose:** Full review, edit, simulate, and route panel for a single proposal.

**Header:**

* Proposal id, agent, created_at, risk_score, required_approval_level, status.

**Main panes:**

* Left: editable fields (headline, body, CTAs, landing URL, UTM) with inline validation.
* Middle: creative preview (images/video), mocked ad preview, social post preview, email preview, SEO meta preview.
* Right: meta panel: est_metrics (CPL/CPC), token_estimate, AI reasoning text, previous versions, recent performance of similar assets.

**Actions:**

* Approve (single-step) — with optional schedule and budget allocation.
* Approve & Execute — approve then trigger Execution Engine (if user has permission). Before execute, budgetenforcer is called.
* Request changes — sends back to agent with editable comment and optional re-run instruction.
* Reject — mark reason (dropdown + text).
* Escalate — reassign to senior reviewer.
* Simulate ROI — calls analytics replan simulator and returns three plan options.

**Validation & Safe-guards:**

* If requested_amount > campaign daily cap → block and warn.
* If risk_score > threshold or content flagged → require higher-level approval.
* Show policy flags (PII, trademark, platform-policy risk) with hover explanations.

**Audit:**

* All edits are versioned. UI shows diff between original proposal and edited final.

**Acceptance:**

* Approve sends `POST /crm/proposals/{id}/decide` with action payload; execution only after BudgetEnforcer approval; UI shows real-time execution status.

---

## 6. Approval Modal / Workflow

**Purpose:** Lightweight modal to capture decisions fast.

**Elements:**

* Decision summary, cost impact, approver identity, one-line rationale field (mandatory), escalation checkbox (if required), schedule (immediate or time).

**Buttons:**

* Approve, Approve & Execute, Request Changes, Reject.

**Edge cases:**

* If approval timeout configured and no decision taken, UI shows escalations and auto-notify.
* If multiple approvers required, modal shows remaining approvers and enforcement.

**Acceptance:**

* Decision recorded in `approvals` table with signature; modal closes and inbox updates.

---

## 7. Execution Console (Queue & Rollback)

**Purpose:** Monitor live executions, control rollbacks and idempotency.

**Sections:**

* Queue view: scheduled executions, running, completed, failed. Columns: exec_id, proposal_id, platform, status, start_time, external_id, approver.
* Execution detail panel: logs (streamed), API request/response, idempotency token, cost used.
* Rollback control: button to rollback with confirmation and rollback reason.

**Controls:**

* Pause all executions switch (ops-only).
* Re-run failed execution (with dry-run toggle).
* Show spend ledger linked to each execution.

**Acceptance:**

* Rollback sends `POST /rollback/{execution_id}` and updates status; streaming logs show connector responses.

---

## 8. Daily Budget & Spend Control

**Purpose:** Human-set spend caps and day-to-day control center.

**Elements:**

* Global budget slider and input (company level).
* Campaign-level budget controls with forecast impact preview.
* Day picker for per-day overrides.
* Auto-mode toggle with “Orchestrator recommended” value plus acceptance button.
* Budget history timeline and remaining balance.

**Interactions:**

* Set cap → immediate BudgetEnforcer update; UI confirms and notifies agents.
* If human reduces cap, UI prompts to choose auto-replan (3 options) or keep manual plan.

**Validation:**

* Prevent setting cap that is below current committed spend. Show list of affected executions.

**Acceptance:**

* Budget change call updates DB; agents receive event and replan queues; UI reflects new cap.

---

## 9. Policy & Compliance Center

**Purpose:** Display active policies, violations, overrides, and offer override workflow.

**Panels:**

* Current `POLICY_MODE`, loaded policy file version.
* Policy checklist (P-1…P-8) with enforcement status and links to implementation tasks.
* Violation feed: real-time policy alerts with severity, entity, timestamp.
* Override request form: reason, approver, expiry, auto-record event `policy.override.logged`.

**Interactions:**

* Request override triggers approver workflow, records event schema, and shows status.

**Acceptance:**

* Policy loader value visible; override events appear in event stream and get logged in DB.

---

## 10. Analytics & Channel KPIs

**Purpose:** Deep performance analysis by channel, cohort, geography, campaign.

**Views:**

* Overview: channel spend, CTR, CPC, CPL, conversion rate, returning user rate.
* Channel drill: ad groups, creatives, performance by day.
* Cohort analysis: waitlist to beta funnel conversion, retention curves.
* Geo map and UTM breakdown.
* Heatmap link to Hotjar snapshots per landing page.

**Interactions:**

* Date range selector, compare mode, export CSV, annotate chart (notes local to campaign).
* Click any data point → view underlying executions and proposals.

**Acceptance:**

* All charts load within SLO; drilldown returns underlying rows via API; exports complete.

---

## 11. Replan / Scenario Selector

**Purpose:** Show alternative plans and let human choose a plan to enact.

**Layout:**

* Left: current active plan summary.
* Middle: three cards — Primary, Reduced, Emergency. Each shows allocations (social/ads/seo/email), est leads, est cost, time to effect.
* Right: impact preview and rollout actions (Activate plan, Simulate 24h).

**Flow:**

* Click Activate → confirm dialog shows exact actions that will be triggered (pause certain ad groups, push SEO schedule, change email cadence). Human approves -> orchestrator runs plan.

**Acceptance:**

* Plan activation triggers a `campaign.plan.created` event and all agent queues swap accordingly.

---

## 12. Creatives Studio

**Purpose:** Create, manage, and version creatives (images, thumbnails, short vids).

**Panels:**

* Asset library with tags, usage count, last used date.
* Template gallery.
* Editor: simple crop, overlay text, variant generator (AI-driven returns 3 variants).
* Approval pipeline for creatives (similar to proposal approval).

**Interactions:**

* Drag-n-drop to attach creative to proposal.
* Generate variant -> cost estimate (tokens/render cost).

**Acceptance:**

* Asset upload stores in CDN; creatives linked to proposals; usage metrics tracked.

---

## 13. Content Editor (SEO + Blog)

**Purpose:** CMS-like editor for long-form content and SEO.

**Features:**

* Markdown editor with live SEO score and recommended keywords from Atom.Content.
* Auto-generate meta, open graph, and schema markup.
* Schedule publish, attach to campaign, and auto-push to social queue.
* Docs / changelog versioning.

**Acceptance:**

* Published posts appear on site; sitemap updated automatically via Atom.SEO.

---

## 14. Email Funnel Designer

**Purpose:** Visual drip builder for engagement and retention.

**Elements:**

* Canvas with nodes: trigger, email, delay, conditional split (open/click), action.
* Side panel: email editor with preview, AB test variants.
* Send simulation: run on small seeded segment (DRY_RUN).

**Acceptance:**

* Designer saves flows, triggers scheduled sends, tracks open/click metrics.

---

## 15. Connectors / Integrations Management

**Purpose:** Connect, test, and monitor external accounts (Google Ads, LinkedIn, Mail, GA4).

**Sections:**

* Connector list with status, last sync, usage.
* Connector detail: OAuth connect flow, permissions, token rotation button, test connection button.
* Connector logs: last N API calls, errors, policy rejections.

**Safety:**

* Show sandbox vs production credential indicator.
* For tenant mode, show tenant-scoped connector path.

**Acceptance:**

* OAuth boils back to UI, token saved in Vault, test connection passes.

---

## 16. Marketplace / Add-on Manager

**Purpose:** For customers to enable/disable paid integrations and view billing.

**Panels:**

* Marketplace grid: card per integration with pricing, free/premium flag.
* Connect/manage link and usage meter.
* Billing panel: per-integration invoice breakdown.

**Acceptance:**

* Activation creates tenant provisioning; billing hook registers usage.

---

## 17. Users & Roles (RBAC)

**Purpose:** Manage users, roles, and approval chains.

**UI:**

* Users list with roles, last login, assigned campaigns.
* Role editor: define permissions per role (granular).
* Approval groups: define approver chains, escalation paths, and timeouts.

**Acceptance:**

* Role changes take effect immediately; role-based UI elements hide/show accordingly.

---

## 18. Audit Trail / Activity Log

**Purpose:** For compliance and forensics.

**Features:**

* Filterable event log (action, user, target, timestamp). Support export.
* Links to related entities (campaign/proposal/execution).
* Integrity check: show signature field for actions that require it.

**Acceptance:**

* Log entries stored and searchable, hash chain verification available for admins.

---

## 19. Alerts & Incidents

**Purpose:** Incident management and alert inbox.

**Elements:**

* Alerts list grouped by severity.
* Incident detail page: timeline, root cause, actions, owner, status.
* Acknowledge, assign, close actions.
* Pager (optional) config for high-severity alerts.

**Acceptance:**

* Creating an incident posts to ops Slack and creates an `ops/incidents` record.

---

## 20. Testing & Simulation Console

**Purpose:** Run and observe simulated runs, dry-runs and canary guards.

**Panels:**

* Test runner: choose test suite (unit/integration/E2E/load/predictive), set seed, run, see logs and artifacts.
* Canary runner: gated UI to opt-in, set CANARY_DAILY_CAP, start/stop.
* Test artifacts viewer: JUnit / k6 / model metrics.

**Safety:**

* Canary requires explicit toggles and admin confirmation; guard script runs client-side validations before start.

**Acceptance:**

* Tests produce `aam/test-reports/*` artifacts; UI shows pass/fail summary.

---

## 21. Model Management (Predictive)

**Purpose:** Manage lead scoring / forecasting models.

**Views:**

* Model registry list (version, created_at, metrics: AUC, MAPE, drift_score).
* Model detail: metrics plots, feature importances, notes, approval state.
* Deploy / rollback buttons (with approval).
* Retrain button with parameter inputs and preview.

**Acceptance:**

* Deploy writes model_version to registry and forces Agents to use new version (or opt-in to retrain).

---

## 22. SLO & Monitoring Dashboard

**Purpose:** Track SLOs and service health.

**Widgets:**

* SLO health (per policy): p95 latency, proposal gen time, approval latency.
* Error budget burn gauge.
* Top failing endpoints.

**Actions:**

* Open runbook for failing SLO, trigger mitigation.

**Acceptance:**

* SLO dashboard reflects Prometheus metrics; Slack alerts tied to thresholds.

---

## 23. Backup & Restore Console

**Purpose:** Manage nightly backups, restores, and test restores.

**UI:**

* Backup schedule list; manual backup trigger.
* Restore wizard: pick snapshot, target environment (staging), run dry-restore.
* Restore logs and verification diff.

**Acceptance:**

* Restore test passes restore-verify check in CI.

---

## 24. Docs / Runbooks / Support

**Purpose:** Central knowledge base.

**Content:**

* Runbooks for major incidents (BudgetExceeded, ConnectorDown).
* Onboarding guides.
* API docs link (OpenAPI), sample curl commands for common tasks.
* Support contact and SLA.

**Acceptance:**

* All runbooks linked in Alerts UI; docs updated with latest policy version.

---

# UX flows to specify (detailed)

Provide these as sequences for the agent to implement.

### Flow A — Proposal approve → execute

1. Reviewer opens Proposal Detail.
2. Click Approve & Execute.
3. UI calls `POST /crm/proposals/{id}/decide` (approve) → receives approval id.
4. UI calls `POST /execution/execute/{proposal_id}`. Execution Engine calls BudgetEnforcer.
5. If budget approved → execution starts; show streaming log.
6. On complete → update proposal status and campaign timeline.

**Edge cases:** budget denied → show blocking modal with options (reduce spend, request override).

### Flow B — Human reduces daily cap (replan)

1. User sets lower daily cap in Budget screen.
2. UI calls `POST /orchestrator/adjust` with new cap.
3. Orchestrator runs `POST /analytics/replan` and returns 3 plans.
4. UI shows plan cards; user selects Reduced → Orchestrator activates plan; inbox and execution queues are updated.

### Flow C — Canary run opt-in

1. Admin opens Testing Console → Canary Runner.
2. Toggle `ENABLE_CANARY` and set `CANARY_DAILY_CAP` ≤ 100.
3. Confirm checkboxes and provide approver signature.
4. Start → Orchestrator sets canary campaign limits and runs for 72h; UI shows canary dashboard.

---

# Data contracts & API notes (UI-facing)

* All lists are paginated via cursor (preferred).
* Use `GET /crm/proposals?status=pending&limit=25&cursor=...`.
* UI should poll via pub/sub for updates and fall back to polling every 5s when long-poll is unavailable.
* For large exports, UI triggers background export job and polls `/reports/{job_id}`.

---

# Development acceptance criteria (for VS Code agent)

* Every screen has corresponding route and health check.
* Every actionable button calls named API endpoints and handles success/failure states.
* Role-based UI hiding implemented.
* Tests: one E2E test per major flow (approve→execute, reduce cap→replan, create campaign).
* UX smoke tests: keyboard navigation to primary CTA on top-5 screens.

---

# Implementation priorities (first 30 days)

1. Proposal Inbox + Proposal Detail + Approval Modal (HITL core).
2. Budget & Spend Control UI.
3. Execution Console with streaming logs and rollback.
4. Campaign list/detail.
5. Analytics overview and replan selector.
6. Testing & Simulation Console (dry-run first).

---


