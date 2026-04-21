# Pipeline — Build Spec

A private-equity deal pipeline tracker. Custom-built with Claude Code. This
document is the source of truth for scope, data model, and screens. Reference
it from every Claude Code prompt: *"following `docs/spec.md` and
`docs/design-rules.md`, build ..."*.

## 1. Product summary

Replaces an Excel tracker. Single-team internal tool (no external users). Stores
the firm's entire deal funnel from sourced through closed, with a full audit
trail, revisioned financial snapshots, and enough analytics to ask *"how are we
converting, by banker, by sector, over time?"*

Security is deprioritized — this is an internal tool behind an auth gate. But
every write is audit-logged for diligence defensibility.

## 2. Stack

- **Frontend:** React + TypeScript + Tailwind + shadcn/ui + Radix primitives.
- **Backend:** Node.js + tRPC + Postgres 15. Drizzle ORM.
- **Auth:** Clerk, or an email allow-list if Clerk is overkill.
- **Hosting:** Vercel (frontend) + Railway / Render / Neon (Postgres). All
  deployable from a monorepo.
- **Charts:** Recharts for dashboard tiles.
- **Tables:** TanStack Table for the pipeline grid.
- **Keyboard/command palette:** cmdk.
- **Drag-and-drop (board view):** dnd-kit.
- **Forms:** React Hook Form + Zod.
- **Dates:** date-fns. Store UTC; display in IST (Asia/Kolkata).

## 3. Data model

Full schema lives in `migrations/0001_initial_schema.sql`. Reference data seed
in `0002`. Sample deals for dev in `0003`. Summary:

- `users` — accounts and roles (admin / analyst / partner / viewer).
- `sectors`, `sub_sectors`, `stages`, `rejection_reasons` — reference tables.
- `sources` — bankers / firms / proprietary channels. First-class records so we
  can compute banker performance.
- `deals` — the main record. ~40 columns mirroring the Excel spec, including
  classification, commercial terms, POC, scoring, artifact links, decision
  fields, retrospective.
- `financials` — normalized snapshots. Every revision is an insert (new
  `as_of_date`). Unique key on `(deal_id, fiscal_year, quarter, period_type,
  as_of_date)`. Latest snapshot per `(year, quarter, period_type)` is the
  current value; the rest is history.
- `stage_events` — every stage transition. Auto-insert when `deals.current_stage`
  changes.
- `audit_log` — field-level write history on every table. Populated by a
  generic trigger or ORM-level middleware.
- `saved_views` — per-user pipeline grid configs (filters + sort + columns).

### Period types for financials

Five types: `Actual_Audited`, `Actual_Unaudited`, `Estimate`, `YTD`,
`Projection`. Covers everything a number can be during diligence.

### Revision behavior

Never update financial rows in place. Always insert a new row with a new
`as_of_date`. The UI shows latest by default; a "history" toggle reveals the
evolution. This is the feedback loop for reviewing whether management hit their
own projections 12–18 months later.

## 4. Screens

### 4.1 Sidebar (persistent)

240 px expanded, 56 px collapsed. Sections:

- Pipeline (with saved views nested under)
- Board
- Dashboard
- Sources
- Archive
- Settings
- User menu at bottom

### 4.2 Pipeline grid

Main view. All deals, filtered + sorted + paginated.

- Default: ~12 visible columns. Toggle "Show all columns" expands to 43.
- Compact / comfortable row-density toggle, top-right.
- Filter bar below top bar: chips for active filters, `+ Add filter` to add.
  Supports any column, including ranges on numeric and date fields.
- Sort by clicking column headers. Multi-sort with shift-click.
- Saved views in the sidebar as sub-items.
- Row click → slide-over deal detail (right, 640 px wide). Grid stays visible
  beneath.
- Command palette (`⌘K`): quick jump to a deal, create new deal, change stage,
  run a saved view.
- `Export to Excel` button — downloads current filtered view as `.xlsx`.

### 4.3 Deal detail (slide-over)

Tabs: **Overview / Financials / Stages / Artifacts / Decision / Activity**.

**Overview**: inline-editable core fields. Company, source, sector, sub-sector,
geography, POC, current stage, deal status, priority, owner, scoring,
description, thesis, notes.

**Financials**: matrix. Rows = metrics (Revenue, EBITDA, PAT, Gross Profit, Net
Debt). Columns = each `(fiscal_year, period_type)` combination with at least
one snapshot. `+ Add period` inserts a new snapshot set. `Show history` toggle
reveals every `as_of_date`. Click a cell → history popover for that
(year, period_type, metric).

**Stages**: vertical timeline of transitions with date / who / notes. Read-only
here — stage changes happen on the Overview tab and auto-log.

**Artifacts**: tiles for deck / dataroom / IC memo / call transcript / audited
financials. Each is a URL with display metadata.

**Decision**: decision date, primary + secondary rejection reasons, analysis
text, post-decision retrospective outcome + notes.

**Activity**: audit log filtered to this deal.

### 4.4 Board / kanban

Columns = stages in sort order. Active stages on the left; terminal stages
(Closed / Passed / Lost / On Hold) parked on the right or collapsible.

Cards show company, sector pill, ask, valuation, last-updated. Drag to change
stage; dragging to a terminal stage opens a modal for decision date + reason.

### 4.5 Dashboard

Five tiles, driven by a single date-range filter at the top:

1. **Funnel** — deals at each stage with conversion % between stages.
2. **Deals by sector** — bar chart.
3. **Banker performance** — sources table: sourced / progressed past first call
   / closed / total capital deployed.
4. **Rejection reasons** — pie, by primary reason.
5. **Cycle time** — avg days from `date_contacted` to `date_decision`,
   split by outcome (closed / passed / lost).

### 4.6 Sources / banker directory

Table of sources with banker performance stats. Click a source → their deal
history with outcomes.

### 4.7 Settings

- User management (add / remove / role).
- Reference data editor (sectors, stages, rejection reasons).
- Audit log viewer (firm-wide, filterable).

## 5. Business rules

- **Deal ID format**: `BHF-YYYY-NNNN`. Auto-generated on create; `NNNN` resets
  each calendar year.
- **Stage transitions**: any user with `analyst` role or above can change a
  deal's stage. Transition is logged in `stage_events`.
- **Decision fields**: required when `deal_status` moves to `passed`, `lost`,
  or `closed`. Enforced at the API layer and in the UI.
- **Archiving**: soft delete only. `deals.archived = TRUE` hides from default
  views but keeps history.
- **Audit log**: every update to `deals`, `financials`, `sources`, `users`,
  reference tables. Populated via Drizzle middleware or a Postgres trigger —
  pick one and be consistent.
- **Permissions**: viewer = read-only; analyst = write deals + financials;
  partner = + decision fields + reference data; admin = + users. Enforce on the
  API, not just the UI.

## 6. Build phases

### Phase 1 (week 1–2): Foundation

- Monorepo scaffold (pnpm + Turbo, or similar).
- Migrations applied; seed scripts tested.
- Auth wired up.
- Sidebar + pipeline grid rendering real data from the seed.
- shadcn/ui installed; design-system components built per `docs/design-rules.md`
  (Button, Pill, Table, Dropdown, DateField, SlideOver, Modal, Toast, Input,
  Textarea, Select, Tabs).

### Phase 2 (week 3–4): Deal detail + financials

- Slide-over panel with all six tabs.
- Financials matrix: add-period flow, history toggle, cell history popover.
- Inline editing on Overview tab.
- Stage transition flow + auto-logging.
- Audit-log writes plumbed through Drizzle middleware.

### Phase 3 (week 5): Board + filters + saved views

- Kanban with drag-to-change-stage + decision modal on terminal drop.
- Filter bar on grid + board.
- Saved views CRUD + sidebar rendering.

### Phase 4 (week 6): Dashboard + sources + audit viewer

- Five dashboard tiles with date-range filter.
- Sources table + per-source detail.
- Settings: users, reference data editor, firm-wide audit viewer.

### Phase 5 (week 7): Polish

- `⌘K` command palette.
- Keyboard shortcuts (`n` new deal, `/` focus filter, `j/k` row navigation,
  `e` edit mode, `esc` close panel, `?` shortcut cheat-sheet).
- Compact / comfortable density toggle.
- Light / dark mode.
- Empty states, loading skeletons, error toasts.
- `Export to Excel`.
- Mobile: responsive grid becomes a card list; read-only below 900 px.

### Phase 6: Migration

- Import Excel → `deals` + `financials` via a one-off script in `scripts/`.
- Parallel use for 1 week.
- Cut over; archive the Excel.

## 7. Keyboard shortcuts

| Shortcut    | Action                                              |
|-------------|-----------------------------------------------------|
| `⌘K`        | Command palette                                     |
| `n`         | New deal                                            |
| `/`         | Focus filter bar                                    |
| `j` / `k`   | Next / previous row in grid                         |
| `Enter`     | Open detail for selected row                        |
| `Esc`       | Close slide-over / modal / palette                  |
| `e`         | Edit mode in detail panel (if not already)          |
| `⌘S`        | Save current edits                                  |
| `g p`       | Go to Pipeline                                      |
| `g b`       | Go to Board                                         |
| `g d`       | Go to Dashboard                                     |
| `?`         | Show shortcut cheat-sheet                           |

## 8. Non-goals

- No public-facing surface area.
- No multi-tenancy.
- No email / Slack notifications in v1 — consider after usage baseline.
- No full-text search across artifact content — URL-only links in v1.
- No mobile write surface in v1. Desktop is the primary form factor.
