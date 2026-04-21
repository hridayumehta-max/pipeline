-- Reference data: stages, sectors, rejection reasons.
-- Edit via Settings UI after bootstrap; this is the initial load.

-- ---------------------------------------------------------------------------
-- Stages
-- ---------------------------------------------------------------------------

INSERT INTO stages (code, name, sort_order, is_terminal, terminal_type) VALUES
  ('sourced',          'Sourced',           10, FALSE, NULL),
  ('first_contact',    'First Contact',     20, FALSE, NULL),
  ('first_call',       'First Call',        30, FALSE, NULL),
  ('nda',              'NDA',               40, FALSE, NULL),
  ('im_received',      'IM Received',       50, FALSE, NULL),
  ('initial_review',   'Initial Review',    60, FALSE, NULL),
  ('management_call',  'Management Call',   70, FALSE, NULL),
  ('site_visit',       'Site Visit',        80, FALSE, NULL),
  ('deep_diligence',   'Deep Diligence',    90, FALSE, NULL),
  ('ic_review',        'IC Review',        100, FALSE, NULL),
  ('term_sheet',       'Term Sheet',       110, FALSE, NULL),
  ('legal',            'Legal / SPA',      120, FALSE, NULL),
  ('closed',           'Closed',           130, TRUE,  'closed'),
  ('passed',           'Passed',           900, TRUE,  'passed'),
  ('lost',             'Lost',             910, TRUE,  'lost'),
  ('on_hold',          'On Hold',          920, TRUE,  'on_hold');

-- ---------------------------------------------------------------------------
-- Sectors & sub-sectors
-- ---------------------------------------------------------------------------

INSERT INTO sectors (code, name, sort_order) VALUES
  ('consumer',       'Consumer',            10),
  ('healthcare',     'Healthcare',          20),
  ('financial',      'Financial Services',  30),
  ('tech',           'Technology',          40),
  ('industrial',     'Industrial',          50),
  ('services',       'Business Services',   60),
  ('materials',      'Materials & Chem',    70),
  ('energy',         'Energy & Utilities',  80),
  ('real_estate',    'Real Estate',         90);

INSERT INTO sub_sectors (code, sector_code, name, sort_order) VALUES
  ('consumer.food',          'consumer',   'Food & Beverage',      10),
  ('consumer.nutra',         'consumer',   'Nutraceuticals',       20),
  ('consumer.apparel',       'consumer',   'Apparel & Lifestyle',  30),
  ('consumer.d2c',           'consumer',   'D2C Brands',           40),
  ('consumer.qsr',           'consumer',   'QSR & Restaurants',    50),
  ('healthcare.pharma',      'healthcare', 'Pharma',               10),
  ('healthcare.medtech',     'healthcare', 'Medical Devices',      20),
  ('healthcare.services',    'healthcare', 'Hospitals & Clinics',  30),
  ('healthcare.diagnostics', 'healthcare', 'Diagnostics',          40),
  ('financial.lending',      'financial',  'Lending / NBFC',       10),
  ('financial.insurance',    'financial',  'Insurance',            20),
  ('financial.wealth',       'financial',  'Wealth & AMC',         30),
  ('financial.fintech',      'financial',  'Fintech',              40),
  ('tech.saas',              'tech',       'SaaS',                 10),
  ('tech.marketplace',       'tech',       'Marketplace',          20),
  ('tech.services',          'tech',       'IT Services',          30),
  ('tech.ai',                'tech',       'AI / ML',              40),
  ('industrial.manuf',       'industrial', 'Manufacturing',        10),
  ('industrial.auto',        'industrial', 'Auto Components',      20),
  ('industrial.logistics',   'industrial', 'Logistics',            30),
  ('services.staffing',      'services',   'Staffing',             10),
  ('services.bpo',           'services',   'BPO / KPO',            20),
  ('services.edu',           'services',   'Education',            30),
  ('materials.specialty',    'materials',  'Specialty Chemicals',  10),
  ('materials.agri',         'materials',  'Agri-Inputs',          20),
  ('energy.renewables',      'energy',     'Renewables',           10),
  ('real_estate.commercial', 'real_estate','Commercial RE',        10),
  ('real_estate.residential','real_estate','Residential RE',       20);

-- ---------------------------------------------------------------------------
-- Rejection reasons
-- ---------------------------------------------------------------------------

INSERT INTO rejection_reasons (code, name, category, sort_order) VALUES
  ('valuation_high',     'Valuation too high',        'commercial',  10),
  ('ask_size',           'Ask size outside mandate',  'commercial',  20),
  ('stake_insufficient', 'Stake insufficient',        'commercial',  30),
  ('margins_weak',       'Weak margin profile',       'financial',   40),
  ('growth_slow',        'Growth below threshold',    'financial',   50),
  ('leverage_high',      'Leverage too high',         'financial',   60),
  ('governance',         'Governance concerns',       'qualitative', 70),
  ('team_weak',          'Management team weak',      'qualitative', 80),
  ('market_small',       'Addressable market small',  'market',      90),
  ('competitive',        'Competitive pressure',     'market',     100),
  ('sector_avoid',       'Sector outside focus',      'strategic',  110),
  ('geo_avoid',          'Geography outside focus',   'strategic',  120),
  ('timing',             'Timing / cycle concern',    'strategic',  130),
  ('regulatory',         'Regulatory risk',           'risk',       140),
  ('concentration',      'Customer concentration',    'risk',       150),
  ('diligence_red_flag', 'Diligence red flag',        'risk',       160),
  ('lost_competitive',   'Lost to competitor',        'outcome',    170),
  ('deal_died',          'Deal died (seller-side)',   'outcome',    180),
  ('other',              'Other',                     'other',      999);
