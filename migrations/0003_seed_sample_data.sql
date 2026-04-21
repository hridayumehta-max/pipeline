-- Sample data for development. Do NOT run in production.
-- ~20 deals across stages, with realistic financials and stage history.

-- ---------------------------------------------------------------------------
-- Users
-- ---------------------------------------------------------------------------

INSERT INTO users (id, email, name, role) VALUES
  ('u_hriday',  'hriday@bhf.example',  'Hriday Mehta',   'admin'),
  ('u_arjun',   'arjun@bhf.example',   'Arjun Shah',     'partner'),
  ('u_priya',   'priya@bhf.example',   'Priya Kapoor',   'analyst'),
  ('u_vikram',  'vikram@bhf.example',  'Vikram Reddy',   'analyst');

-- ---------------------------------------------------------------------------
-- Sources
-- ---------------------------------------------------------------------------

INSERT INTO sources (id, name, firm, type, email, relationship_owner, last_contact_date) VALUES
  ('11111111-1111-1111-1111-111111111111', 'Rohit Malhotra',  'Avendus',        'banker',      'rohit@avendus.example',  'u_arjun',  '2026-04-10'),
  ('22222222-2222-2222-2222-222222222222', 'Kunal Desai',     'Spark Capital',  'banker',      'kunal@spark.example',    'u_hriday', '2026-03-28'),
  ('33333333-3333-3333-3333-333333333333', 'Neha Iyer',       'o3 Capital',     'banker',      'neha@o3.example',        'u_arjun',  '2026-04-15'),
  ('44444444-4444-4444-4444-444444444444', 'Ankit Sinha',     'Unitus Capital', 'banker',      'ankit@unitus.example',   'u_priya',  '2026-02-20'),
  ('55555555-5555-5555-5555-555555555555', 'Proprietary',     NULL,             'proprietary', NULL,                     'u_hriday', '2026-04-18'),
  ('66666666-6666-6666-6666-666666666666', 'Inbound',         NULL,             'inbound',     NULL,                     NULL,       NULL),
  ('77777777-7777-7777-7777-777777777777', 'Meera Joshi',     'JM Financial',   'banker',      'meera@jm.example',       'u_arjun',  '2026-03-05');

-- ---------------------------------------------------------------------------
-- Deals
-- ---------------------------------------------------------------------------

INSERT INTO deals (
  deal_id, company_name, source_id, date_contacted,
  sector_code, sub_sector_code, geography, headquarters,
  ask_cr, valuation_cr, stake_pct, deal_type,
  poc_name, poc_role, poc_email,
  current_stage, deal_status, priority, owner_id,
  score_strategic, score_financial, score_team, score_market, score_overall,
  deck_url, dataroom_url,
  description, thesis
) VALUES
  ('BHF-2026-0001', 'Verdant Foods',      '11111111-1111-1111-1111-111111111111', '2026-01-08',
   'consumer', 'consumer.food', 'India', 'Mumbai',
   150, 1200, 12.5, 'Primary',
   'Ravi Menon', 'CEO', 'ravi@verdant.example',
   'ic_review', 'active', 'high', 'u_arjun',
   5, 4, 5, 4, 4.50,
   'https://drive.example/verdant-deck', 'https://drive.example/verdant-dr',
   'Premium packaged food brand, pan-India distribution.',
   'Category leader in clean-label segment with 45% YoY growth and strong founder-CEO.'),

  ('BHF-2026-0002', 'Nourish Labs',       '22222222-2222-2222-2222-222222222222', '2026-01-22',
   'consumer', 'consumer.nutra', 'India', 'Bangalore',
   80, 650, 12.0, 'Primary + Secondary',
   'Sanjana Rao', 'Founder', 'sanjana@nourish.example',
   'deep_diligence', 'active', 'high', 'u_priya',
   4, 4, 4, 5, 4.25,
   'https://drive.example/nourish-deck', 'https://drive.example/nourish-dr',
   'D2C nutraceuticals brand with strong digital funnel.',
   'Riding nutraceuticals wave, 70% repeat rate, unit economics turning positive.'),

  ('BHF-2026-0003', 'Stellar Diagnostics', '33333333-3333-3333-3333-333333333333', '2025-11-14',
   'healthcare', 'healthcare.diagnostics', 'India', 'Hyderabad',
   200, 1800, 11.0, 'Primary',
   'Dr. Anand Rao', 'MD', 'anand@stellar.example',
   'term_sheet', 'active', 'high', 'u_arjun',
   5, 5, 4, 4, 4.50,
   'https://drive.example/stellar-deck', 'https://drive.example/stellar-dr',
   'Chain of 80+ diagnostic centres across south India.',
   'Dominant regional player, rolling up fragmented local labs, clear path to 200 centres.'),

  ('BHF-2026-0004', 'FinPay Technologies', '55555555-5555-5555-5555-555555555555', '2026-02-01',
   'financial', 'financial.fintech', 'India', 'Bangalore',
   100, 900, 11.0, 'Primary',
   'Karthik Iyer', 'CEO', 'karthik@finpay.example',
   'first_call', 'active', 'medium', 'u_vikram',
   4, 3, 4, 4, 3.75,
   'https://drive.example/finpay-deck', NULL,
   'B2B payments infrastructure for SMBs.',
   'Large TAM, but watch RBI regulation and take-rate compression.'),

  ('BHF-2026-0005', 'Apex Auto Components', '44444444-4444-4444-4444-444444444444', '2025-10-03',
   'industrial', 'industrial.auto', 'India', 'Pune',
   120, 950, 12.6, 'Secondary',
   'Rajiv Khanna', 'CFO', 'rajiv@apex.example',
   'passed', 'passed', 'low', 'u_priya',
   2, 3, 3, 2, 2.50,
   'https://drive.example/apex-deck', 'https://drive.example/apex-dr',
   'Tier-2 auto components supplier to domestic OEMs.',
   NULL),

  ('BHF-2026-0006', 'EduBridge Academy',   '22222222-2222-2222-2222-222222222222', '2026-02-18',
   'services', 'services.edu', 'India', 'Delhi',
   60, 450, 13.3, 'Primary',
   'Meera Joshi', 'Co-founder', 'meera@edubridge.example',
   'management_call', 'active', 'medium', 'u_priya',
   4, 3, 5, 4, 4.00,
   'https://drive.example/edubridge-deck', NULL,
   'Test-prep platform for government exams.',
   'Sticky cohort model, strong founder-market fit, modest margins until scale.'),

  ('BHF-2026-0007', 'Helios Renewables',   '77777777-7777-7777-7777-777777777777', '2025-09-20',
   'energy', 'energy.renewables', 'India', 'Gurugram',
   300, 2500, 12.0, 'Primary',
   'Amitabh Singh', 'CEO', 'amitabh@helios.example',
   'legal', 'active', 'high', 'u_arjun',
   5, 5, 4, 5, 4.75,
   'https://drive.example/helios-deck', 'https://drive.example/helios-dr',
   'Solar + storage IPP with 800 MW operational capacity.',
   'Infrastructure-like cashflows, strong PPA book, management has scaled two prior platforms.'),

  ('BHF-2026-0008', 'TrueCraft Apparel',   '11111111-1111-1111-1111-111111111111', '2025-12-05',
   'consumer', 'consumer.apparel', 'India', 'Bangalore',
   75, 550, 13.6, 'Primary',
   'Divya Nair',   'CEO', 'divya@truecraft.example',
   'lost', 'lost', 'medium', 'u_priya',
   3, 3, 4, 3, 3.25,
   'https://drive.example/truecraft-deck', NULL,
   'Contemporary ethnic wear D2C brand.',
   NULL),

  ('BHF-2026-0009', 'Medora Hospitals',    '33333333-3333-3333-3333-333333333333', '2026-03-12',
   'healthcare', 'healthcare.services', 'India', 'Chennai',
   250, 2000, 12.5, 'Primary',
   'Dr. Sunita Menon', 'Chairperson', 'sunita@medora.example',
   'im_received', 'active', 'high', 'u_arjun',
   4, 4, 4, 4, 4.00,
   'https://drive.example/medora-deck', 'https://drive.example/medora-dr',
   '4-hospital chain in Tamil Nadu, 1,200 beds.',
   'Single-state dominance, EBITDA margins expanding post-COVID normalization.'),

  ('BHF-2026-0010', 'Saffron SaaS',        '66666666-6666-6666-6666-666666666666', '2026-03-28',
   'tech', 'tech.saas', 'India', 'Bangalore',
   50, 400, 12.5, 'Primary',
   'Nikhil Arora', 'CEO', 'nikhil@saffron.example',
   'first_contact', 'active', 'low', 'u_vikram',
   3, 3, 3, 3, 3.00,
   NULL, NULL,
   'Vertical SaaS for logistics.',
   NULL),

  ('BHF-2026-0011', 'Aarogya Pharma',      '77777777-7777-7777-7777-777777777777', '2025-08-14',
   'healthcare', 'healthcare.pharma', 'India', 'Ahmedabad',
   180, 1500, 12.0, 'Primary + Secondary',
   'Dr. Pankaj Shah', 'MD', 'pankaj@aarogya.example',
   'closed', 'closed', 'high', 'u_hriday',
   5, 5, 5, 4, 4.75,
   'https://drive.example/aarogya-deck', 'https://drive.example/aarogya-dr',
   'API + formulations player in chronic therapies.',
   'Vertically integrated, US-filings pipeline, strong family-owned governance rebuild.'),

  ('BHF-2026-0012', 'Indus Logistics',     '44444444-4444-4444-4444-444444444444', '2026-01-30',
   'industrial', 'industrial.logistics', 'India', 'Mumbai',
   90, 700, 12.9, 'Primary',
   'Farhan Shaikh', 'CEO', 'farhan@indus.example',
   'initial_review', 'active', 'medium', 'u_priya',
   3, 3, 4, 4, 3.50,
   'https://drive.example/indus-deck', NULL,
   'Tech-enabled 3PL focused on e-commerce.',
   NULL),

  ('BHF-2026-0013', 'Bloom Beauty',        '55555555-5555-5555-5555-555555555555', '2026-04-02',
   'consumer', 'consumer.d2c', 'India', 'Mumbai',
   40, 320, 12.5, 'Primary',
   'Isha Agarwal', 'Founder', 'isha@bloom.example',
   'sourced', 'active', 'medium', 'u_vikram',
   NULL, NULL, NULL, NULL, NULL,
   NULL, NULL,
   'Clean beauty D2C brand.',
   NULL),

  ('BHF-2026-0014', 'Coral Wealth',        '22222222-2222-2222-2222-222222222222', '2025-11-22',
   'financial', 'financial.wealth', 'India', 'Mumbai',
   130, 1100, 11.8, 'Primary',
   'Siddharth Gupta', 'CEO', 'sid@coral.example',
   'on_hold', 'on_hold', 'medium', 'u_arjun',
   4, 3, 4, 3, 3.50,
   'https://drive.example/coral-deck', NULL,
   'Distributor-led wealth platform for HNIs.',
   NULL),

  ('BHF-2026-0015', 'Zenith Specialty Chemicals', '11111111-1111-1111-1111-111111111111', '2026-02-25',
   'materials', 'materials.specialty', 'India', 'Vadodara',
   220, 1700, 12.9, 'Primary',
   'Prakash Patel', 'MD', 'prakash@zenith.example',
   'site_visit', 'active', 'high', 'u_arjun',
   4, 5, 4, 4, 4.25,
   'https://drive.example/zenith-deck', 'https://drive.example/zenith-dr',
   'Specialty chemicals exporter, niche intermediates.',
   'Margin profile in top decile; export tailwinds, capacity expansion underway.'),

  ('BHF-2026-0016', 'Orbit Insurance',     '77777777-7777-7777-7777-777777777777', '2026-03-20',
   'financial', 'financial.insurance', 'India', 'Mumbai',
   160, 1400, 11.4, 'Primary',
   'Anuradha Nair', 'CEO', 'anuradha@orbit.example',
   'nda',          'active', 'medium', 'u_priya',
   3, 4, 4, 4, 3.75,
   NULL, NULL,
   'General insurance broker, focus on SME.',
   NULL),

  ('BHF-2026-0017', 'Harvest Agri',        '44444444-4444-4444-4444-444444444444', '2025-12-15',
   'materials', 'materials.agri', 'India', 'Indore',
   70, 600, 11.7, 'Primary',
   'Bhavesh Gupta', 'CEO', 'bhavesh@harvest.example',
   'passed',       'passed', 'low', 'u_priya',
   2, 3, 3, 3, 2.75,
   'https://drive.example/harvest-deck', NULL,
   'Farm inputs and advisory platform.',
   NULL),

  ('BHF-2026-0018', 'Clarity Edtech',      '66666666-6666-6666-6666-666666666666', '2026-04-15',
   'services', 'services.edu', 'India', 'Bangalore',
   35, 250, 14.0, 'Primary',
   'Rishabh Verma', 'Co-founder', 'rishabh@clarity.example',
   'sourced',      'active', 'low', 'u_vikram',
   NULL, NULL, NULL, NULL, NULL,
   NULL, NULL,
   'K-12 learning platform.',
   NULL),

  ('BHF-2026-0019', 'Summit Logistics',    '33333333-3333-3333-3333-333333333333', '2026-03-08',
   'industrial', 'industrial.logistics', 'India', 'Chennai',
   110, 900, 12.2, 'Primary',
   'Deepak Raman', 'CEO', 'deepak@summit.example',
   'initial_review', 'active', 'medium', 'u_arjun',
   4, 4, 4, 4, 4.00,
   'https://drive.example/summit-deck', 'https://drive.example/summit-dr',
   'Cold-chain logistics operator.',
   'Structural tailwind from pharma + QSR cold-chain demand.'),

  ('BHF-2026-0020', 'Nova AI',             '55555555-5555-5555-5555-555555555555', '2026-04-18',
   'tech', 'tech.ai', 'India', 'Bangalore',
   45, 500, 9.0, 'Primary',
   'Aditi Kumar', 'CEO', 'aditi@nova.example',
   'first_contact', 'active', 'high', 'u_hriday',
   4, 2, 5, 5, 4.00,
   'https://drive.example/nova-deck', NULL,
   'Applied AI / co-pilot for legal teams.',
   'Top-tier founding team, but stage-earlier than mandate — monitoring.');

-- Fill a couple of decided deals
UPDATE deals SET
  date_decision = '2025-12-20',
  rejection_reason_code = 'valuation_high',
  decision_analysis = 'Ask implied 28x FY26 EBITDA vs. our ceiling of 18-20x for sector.'
WHERE deal_id = 'BHF-2026-0005';

UPDATE deals SET
  date_decision = '2026-02-14',
  rejection_reason_code = 'lost_competitive',
  decision_analysis = 'Lost to PE fund offering 200cr at same stake.'
WHERE deal_id = 'BHF-2026-0008';

UPDATE deals SET
  date_decision = '2026-01-10',
  rejection_reason_code = 'sector_avoid',
  decision_analysis = 'Agri-inputs outside current sector focus.'
WHERE deal_id = 'BHF-2026-0017';

UPDATE deals SET
  date_decision = '2026-01-25'
WHERE deal_id = 'BHF-2026-0011';

-- ---------------------------------------------------------------------------
-- Financials (a few representative deals)
-- ---------------------------------------------------------------------------

-- Verdant Foods: FY24 audited, FY25 unaudited, FY26 projection
INSERT INTO financials (deal_id, fiscal_year, period_type, revenue_cr, ebitda_cr, pat_cr, gross_profit_cr, net_debt_cr, as_of_date, source, entered_by) VALUES
  ('BHF-2026-0001', 'FY24', 'Actual_Audited',   420,  58,  32, 168,  45, '2026-01-08', 'Company IM Jan 2026', 'u_priya'),
  ('BHF-2026-0001', 'FY25', 'Actual_Unaudited', 590,  88,  52, 240,  32, '2026-01-08', 'Company IM Jan 2026', 'u_priya'),
  ('BHF-2026-0001', 'FY26', 'Projection',       820, 138,  86, 340,  10, '2026-01-08', 'Company IM Jan 2026', 'u_priya'),
  -- Revised projection after mgmt call
  ('BHF-2026-0001', 'FY26', 'Projection',       790, 128,  78, 325,  12, '2026-03-15', 'Mgmt call Mar 2026',  'u_arjun');

-- Nourish Labs
INSERT INTO financials (deal_id, fiscal_year, period_type, revenue_cr, ebitda_cr, pat_cr, as_of_date, source, entered_by) VALUES
  ('BHF-2026-0002', 'FY24', 'Actual_Audited',   180, 22, 10, '2026-01-22', 'Company IM', 'u_priya'),
  ('BHF-2026-0002', 'FY25', 'Actual_Unaudited', 280, 42, 22, '2026-01-22', 'Company IM', 'u_priya'),
  ('BHF-2026-0002', 'FY26', 'Projection',       400, 68, 40, '2026-01-22', 'Company IM', 'u_priya');

-- Stellar Diagnostics
INSERT INTO financials (deal_id, fiscal_year, period_type, revenue_cr, ebitda_cr, pat_cr, net_debt_cr, as_of_date, entered_by) VALUES
  ('BHF-2026-0003', 'FY24', 'Actual_Audited',   310,  72,  44,  60, '2025-11-14', 'u_arjun'),
  ('BHF-2026-0003', 'FY25', 'Actual_Audited',   395,  98,  62,  55, '2025-11-14', 'u_arjun'),
  ('BHF-2026-0003', 'FY26', 'Projection',       490, 130,  85,  40, '2025-11-14', 'u_arjun');

-- Helios Renewables
INSERT INTO financials (deal_id, fiscal_year, period_type, revenue_cr, ebitda_cr, pat_cr, net_debt_cr, as_of_date, entered_by) VALUES
  ('BHF-2026-0007', 'FY24', 'Actual_Audited',   520, 380, 140, 2400, '2025-09-20', 'u_arjun'),
  ('BHF-2026-0007', 'FY25', 'Actual_Audited',   680, 495, 190, 2700, '2025-09-20', 'u_arjun'),
  ('BHF-2026-0007', 'FY26', 'Projection',       860, 625, 245, 3100, '2025-09-20', 'u_arjun');

-- Aarogya (closed)
INSERT INTO financials (deal_id, fiscal_year, period_type, revenue_cr, ebitda_cr, pat_cr, net_debt_cr, as_of_date, entered_by) VALUES
  ('BHF-2026-0011', 'FY24', 'Actual_Audited',   720, 180, 110, 150, '2025-08-14', 'u_hriday'),
  ('BHF-2026-0011', 'FY25', 'Actual_Audited',   890, 230, 145, 120, '2025-11-30', 'u_hriday'),
  ('BHF-2026-0011', 'FY26', 'Projection',      1100, 295, 190, 100, '2025-11-30', 'u_hriday');

-- ---------------------------------------------------------------------------
-- Stage events (a couple of histories)
-- ---------------------------------------------------------------------------

INSERT INTO stage_events (deal_id, from_stage, to_stage, changed_by, changed_at) VALUES
  ('BHF-2026-0001', NULL,            'sourced',        'u_arjun',  '2026-01-08 10:00+05:30'),
  ('BHF-2026-0001', 'sourced',       'first_contact',  'u_arjun',  '2026-01-10 14:20+05:30'),
  ('BHF-2026-0001', 'first_contact', 'first_call',     'u_arjun',  '2026-01-14 11:00+05:30'),
  ('BHF-2026-0001', 'first_call',    'nda',            'u_priya',  '2026-01-20 09:30+05:30'),
  ('BHF-2026-0001', 'nda',           'im_received',    'u_priya',  '2026-01-28 16:00+05:30'),
  ('BHF-2026-0001', 'im_received',   'initial_review', 'u_priya',  '2026-02-03 11:15+05:30'),
  ('BHF-2026-0001', 'initial_review','management_call','u_arjun',  '2026-02-15 15:00+05:30'),
  ('BHF-2026-0001', 'management_call','site_visit',    'u_arjun',  '2026-03-01 10:00+05:30'),
  ('BHF-2026-0001', 'site_visit',    'deep_diligence', 'u_priya',  '2026-03-12 12:00+05:30'),
  ('BHF-2026-0001', 'deep_diligence','ic_review',      'u_arjun',  '2026-04-08 18:00+05:30');
