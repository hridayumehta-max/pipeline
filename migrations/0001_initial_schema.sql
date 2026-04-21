-- Pipeline: initial schema
-- Postgres 15+. Uses gen_random_uuid() from pgcrypto.

CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- ---------------------------------------------------------------------------
-- Enums
-- ---------------------------------------------------------------------------

CREATE TYPE period_type AS ENUM (
  'Actual_Audited',
  'Actual_Unaudited',
  'Estimate',
  'YTD',
  'Projection'
);

CREATE TYPE deal_status AS ENUM (
  'active',
  'passed',
  'lost',
  'closed',
  'on_hold'
);

CREATE TYPE priority AS ENUM ('high', 'medium', 'low');

CREATE TYPE user_role AS ENUM ('admin', 'analyst', 'partner', 'viewer');

CREATE TYPE source_type AS ENUM (
  'banker',
  'firm',
  'proprietary',
  'referral',
  'inbound'
);

CREATE TYPE terminal_type AS ENUM ('closed', 'passed', 'lost', 'on_hold');

CREATE TYPE audit_action AS ENUM ('insert', 'update', 'delete');

-- ---------------------------------------------------------------------------
-- Users
-- ---------------------------------------------------------------------------

CREATE TABLE users (
  id          TEXT PRIMARY KEY,
  email       TEXT UNIQUE NOT NULL,
  name        TEXT NOT NULL,
  role        user_role NOT NULL DEFAULT 'analyst',
  active      BOOLEAN NOT NULL DEFAULT TRUE,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ---------------------------------------------------------------------------
-- Reference tables
-- ---------------------------------------------------------------------------

CREATE TABLE sectors (
  code        TEXT PRIMARY KEY,
  name        TEXT NOT NULL,
  sort_order  INT  NOT NULL DEFAULT 0,
  active      BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE sub_sectors (
  code         TEXT PRIMARY KEY,
  sector_code  TEXT NOT NULL REFERENCES sectors(code),
  name         TEXT NOT NULL,
  sort_order   INT  NOT NULL DEFAULT 0,
  active       BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE INDEX sub_sectors_sector_code_idx ON sub_sectors(sector_code);

CREATE TABLE stages (
  code           TEXT PRIMARY KEY,
  name           TEXT NOT NULL,
  sort_order     INT  NOT NULL,
  is_terminal    BOOLEAN NOT NULL DEFAULT FALSE,
  terminal_type  terminal_type
);

CREATE TABLE rejection_reasons (
  code        TEXT PRIMARY KEY,
  name        TEXT NOT NULL,
  category    TEXT,
  sort_order  INT  NOT NULL DEFAULT 0,
  active      BOOLEAN NOT NULL DEFAULT TRUE
);

-- ---------------------------------------------------------------------------
-- Sources (bankers, firms, proprietary channels)
-- ---------------------------------------------------------------------------

CREATE TABLE sources (
  id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name                TEXT NOT NULL,
  firm                TEXT,
  type                source_type NOT NULL,
  email               TEXT,
  phone               TEXT,
  relationship_owner  TEXT REFERENCES users(id),
  last_contact_date   DATE,
  notes               TEXT,
  active              BOOLEAN NOT NULL DEFAULT TRUE,
  created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX sources_type_idx ON sources(type) WHERE active = TRUE;

-- ---------------------------------------------------------------------------
-- Deals
-- ---------------------------------------------------------------------------

CREATE TABLE deals (
  deal_id                           TEXT PRIMARY KEY,
  company_name                      TEXT NOT NULL,

  -- Source
  source_id                         UUID REFERENCES sources(id),
  date_contacted                    DATE,

  -- Classification
  sector_code                       TEXT REFERENCES sectors(code),
  sub_sector_code                   TEXT REFERENCES sub_sectors(code),
  geography                         TEXT,
  headquarters                      TEXT,

  -- Commercial
  ask_cr                            NUMERIC(12, 2),
  valuation_cr                      NUMERIC(12, 2),
  stake_pct                         NUMERIC(5, 2),
  deal_type                         TEXT,

  -- Point of contact
  poc_name                          TEXT,
  poc_role                          TEXT,
  poc_email                         TEXT,
  poc_phone                         TEXT,

  -- Status
  current_stage                     TEXT REFERENCES stages(code),
  deal_status                       deal_status NOT NULL DEFAULT 'active',
  priority                          priority,
  owner_id                          TEXT REFERENCES users(id),

  -- Scoring (1-5 on each axis)
  score_strategic                   INT CHECK (score_strategic BETWEEN 1 AND 5),
  score_financial                   INT CHECK (score_financial BETWEEN 1 AND 5),
  score_team                        INT CHECK (score_team BETWEEN 1 AND 5),
  score_market                      INT CHECK (score_market BETWEEN 1 AND 5),
  score_overall                     NUMERIC(3, 2),

  -- Artifact links
  deck_url                          TEXT,
  dataroom_url                      TEXT,
  ic_memo_url                       TEXT,
  call_transcript_url               TEXT,
  audited_financials_url            TEXT,

  -- Decision
  date_decision                     DATE,
  rejection_reason_code             TEXT REFERENCES rejection_reasons(code),
  rejection_reason_secondary_code   TEXT REFERENCES rejection_reasons(code),
  decision_analysis                 TEXT,

  -- Retrospective
  retrospective_outcome             TEXT,
  retrospective_notes               TEXT,

  -- Free-text
  description                       TEXT,
  thesis                            TEXT,
  notes                             TEXT,

  -- Meta
  archived                          BOOLEAN NOT NULL DEFAULT FALSE,
  created_by                        TEXT REFERENCES users(id),
  created_at                        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at                        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX deals_current_stage_idx   ON deals(current_stage) WHERE archived = FALSE;
CREATE INDEX deals_sector_code_idx     ON deals(sector_code);
CREATE INDEX deals_source_id_idx       ON deals(source_id);
CREATE INDEX deals_date_contacted_idx  ON deals(date_contacted);
CREATE INDEX deals_owner_id_idx        ON deals(owner_id);
CREATE INDEX deals_deal_status_idx     ON deals(deal_status) WHERE archived = FALSE;

-- ---------------------------------------------------------------------------
-- Financials (normalized snapshots, keep every revision)
-- ---------------------------------------------------------------------------

CREATE TABLE financials (
  id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  deal_id          TEXT NOT NULL REFERENCES deals(deal_id) ON DELETE CASCADE,
  fiscal_year      TEXT NOT NULL,          -- e.g. 'FY25'
  quarter          TEXT,                   -- e.g. 'Q3' or NULL for annual
  period_type      period_type NOT NULL,
  revenue_cr       NUMERIC(14, 2),
  ebitda_cr        NUMERIC(14, 2),
  pat_cr           NUMERIC(14, 2),
  gross_profit_cr  NUMERIC(14, 2),
  net_debt_cr      NUMERIC(14, 2),
  as_of_date       DATE NOT NULL,
  source           TEXT,
  notes            TEXT,
  entered_by       TEXT REFERENCES users(id),
  entered_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (deal_id, fiscal_year, quarter, period_type, as_of_date)
);

CREATE INDEX financials_deal_id_idx ON financials(deal_id);

-- ---------------------------------------------------------------------------
-- Stage events (audit trail of stage transitions)
-- ---------------------------------------------------------------------------

CREATE TABLE stage_events (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  deal_id     TEXT NOT NULL REFERENCES deals(deal_id) ON DELETE CASCADE,
  from_stage  TEXT REFERENCES stages(code),
  to_stage    TEXT NOT NULL REFERENCES stages(code),
  changed_by  TEXT REFERENCES users(id),
  changed_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  notes       TEXT
);

CREATE INDEX stage_events_deal_id_idx    ON stage_events(deal_id);
CREATE INDEX stage_events_changed_at_idx ON stage_events(changed_at DESC);

-- ---------------------------------------------------------------------------
-- Audit log (field-level write history on every table)
-- ---------------------------------------------------------------------------

CREATE TABLE audit_log (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  table_name  TEXT NOT NULL,
  record_id   TEXT NOT NULL,
  field_name  TEXT,
  old_value   TEXT,
  new_value   TEXT,
  action      audit_action NOT NULL,
  changed_by  TEXT REFERENCES users(id),
  changed_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX audit_log_record_idx     ON audit_log(table_name, record_id);
CREATE INDEX audit_log_changed_at_idx ON audit_log(changed_at DESC);

-- ---------------------------------------------------------------------------
-- Saved views (per-user pipeline filter/sort/column configs)
-- ---------------------------------------------------------------------------

CREATE TABLE saved_views (
  id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  owner_id         TEXT NOT NULL REFERENCES users(id),
  name             TEXT NOT NULL,
  filters          JSONB NOT NULL DEFAULT '{}'::jsonb,
  sort             JSONB NOT NULL DEFAULT '[]'::jsonb,
  visible_columns  JSONB NOT NULL DEFAULT '[]'::jsonb,
  is_shared        BOOLEAN NOT NULL DEFAULT FALSE,
  created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX saved_views_owner_id_idx ON saved_views(owner_id);
