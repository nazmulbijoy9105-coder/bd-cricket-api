-- ============================================================
-- Bangladesh National Cricket Team API — Full Database Schema
-- Covers: Tests, ODIs, T20Is, all formats from 2000–2026+
-- Governance: Numeric stats only. No copyrighted content.
-- Data types: scores, averages, strike rates, economy, catches
-- ============================================================

PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;

-- ============================================================
-- 1. USERS & ACCESS CONTROL (same as BPL API — private keys only)
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    user_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    username        TEXT    UNIQUE NOT NULL,
    email           TEXT    UNIQUE,
    phone           TEXT,
    password_hash   TEXT    NOT NULL,
    role            TEXT    NOT NULL DEFAULT 'free',
                                        -- superadmin|admin|enterprise|pro|starter|trial|free
    api_key         TEXT    UNIQUE,
    plan            TEXT    DEFAULT 'none',
                                        -- enterprise|pro|starter|trial|none
    calls_today     INTEGER DEFAULT 0,
    calls_limit     INTEGER DEFAULT 0,  -- 0 = no access
    is_approved     INTEGER DEFAULT 0,  -- 1 = admin-approved
    is_active       INTEGER DEFAULT 1,
    company_name    TEXT,
    use_case        TEXT,               -- why they want access
    approved_by     INTEGER,
    approved_at     DATETIME,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_users_api_key ON users(api_key);
CREATE INDEX IF NOT EXISTS idx_users_plan    ON users(plan);

-- ============================================================
-- 2. FORMATS
-- ============================================================
CREATE TABLE IF NOT EXISTS formats (
    format_id   INTEGER PRIMARY KEY,
    code        TEXT UNIQUE NOT NULL,   -- TEST | ODI | T20I | FC | LA | T20
    name        TEXT NOT NULL,
    overs       INTEGER,                -- NULL for Test
    innings     INTEGER DEFAULT 2
);

INSERT OR IGNORE INTO formats VALUES (1,'TEST','Test Match',NULL,4);
INSERT OR IGNORE INTO formats VALUES (2,'ODI','One Day International',50,2);
INSERT OR IGNORE INTO formats VALUES (3,'T20I','T20 International',20,2);
INSERT OR IGNORE INTO formats VALUES (4,'FC','First Class',NULL,4);
INSERT OR IGNORE INTO formats VALUES (5,'LA','List A',50,2);
INSERT OR IGNORE INTO formats VALUES (6,'T20','Twenty20',20,2);

-- ============================================================
-- 3. COUNTRIES / OPPONENTS
-- ============================================================
CREATE TABLE IF NOT EXISTS countries (
    country_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT    UNIQUE NOT NULL,
    abbreviation    TEXT    NOT NULL,   -- AUS, IND, PAK, ENG, SA, NZ, WI, SL, ZIM, AFG...
    is_test_nation  INTEGER DEFAULT 0,
    is_icc_full     INTEGER DEFAULT 0,  -- Full ICC member
    region          TEXT                -- Asia | Oceania | Europe | Africa | Americas | Caribbean
);

INSERT OR IGNORE INTO countries(name,abbreviation,is_test_nation,is_icc_full,region) VALUES
('Bangladesh','BAN',1,1,'Asia'),
('Australia','AUS',1,1,'Oceania'),
('India','IND',1,1,'Asia'),
('Pakistan','PAK',1,1,'Asia'),
('England','ENG',1,1,'Europe'),
('South Africa','SA',1,1,'Africa'),
('New Zealand','NZ',1,1,'Oceania'),
('West Indies','WI',1,1,'Caribbean'),
('Sri Lanka','SL',1,1,'Asia'),
('Zimbabwe','ZIM',1,1,'Africa'),
('Afghanistan','AFG',1,1,'Asia'),
('Ireland','IRE',1,1,'Europe'),
('Scotland','SCO',0,0,'Europe'),
('Netherlands','NED',0,0,'Europe'),
('UAE','UAE',0,0,'Asia'),
('Nepal','NEP',0,0,'Asia'),
('Oman','OMA',0,0,'Asia'),
('Papua New Guinea','PNG',0,0,'Oceania'),
('Namibia','NAM',0,0,'Africa'),
('Kenya','KEN',0,0,'Africa');

-- ============================================================
-- 4. VENUES
-- ============================================================
CREATE TABLE IF NOT EXISTS venues (
    venue_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT    NOT NULL,
    city            TEXT,
    country         TEXT    NOT NULL,
    capacity        INTEGER,
    opened_year     INTEGER,
    is_home_ground  INTEGER DEFAULT 0   -- 1 = Bangladesh home ground
);

INSERT OR IGNORE INTO venues(name,city,country,capacity,opened_year,is_home_ground) VALUES
('Sher-e-Bangla National Cricket Stadium','Mirpur','Bangladesh',26000,2006,1),
('Zahur Ahmed Chowdhury Stadium','Chittagong','Bangladesh',20000,1998,1),
('Sylhet International Cricket Stadium','Sylhet','Bangladesh',18500,2007,1),
('Khulna Division Stadium','Khulna','Bangladesh',15000,2011,1),
('MA Aziz Stadium','Chittagong','Bangladesh',20000,1954,1),
('Bogura Shaheed Chandu Stadium','Bogura','Bangladesh',7000,1986,1),
('Rajshahi Division Stadium','Rajshahi','Bangladesh',8000,1955,1),
('Melbourne Cricket Ground','Melbourne','Australia',100024,1853,0),
('Sydney Cricket Ground','Sydney','Australia',44742,1848,0),
('Eden Gardens','Kolkata','India',66349,1864,0),
('Wankhede Stadium','Mumbai','India',33108,1974,0),
('Lord''s Cricket Ground','London','England',31100,1814,0),
('The Oval','London','England',25500,1845,0),
('R Premadasa Stadium','Colombo','Sri Lanka',35000,1986,0),
('Gaddafi Stadium','Lahore','Pakistan',27000,1959,0),
('National Stadium Karachi','Karachi','Pakistan',34228,1955,0);

-- ============================================================
-- 5. PLAYERS — Bangladesh national team, all-time
-- ============================================================
CREATE TABLE IF NOT EXISTS players (
    player_id           INTEGER PRIMARY KEY,
    name                TEXT    NOT NULL,
    full_name           TEXT,
    role                TEXT,           -- Batsman|Bowler|All-Rounder|Wicket-Keeper
    batting_style       TEXT,           -- RHB|LHB
    bowling_style       TEXT,           -- RAO|LAO|RFM|LFM|OB|LB|SLA|SLC|None
    debut_format        TEXT,           -- TEST|ODI|T20I
    debut_year          INTEGER,
    last_played_year    INTEGER,
    is_active           INTEGER DEFAULT 1,
    -- Test career numeric stats
    test_matches        INTEGER DEFAULT 0,
    test_innings_bat    INTEGER DEFAULT 0,
    test_runs           INTEGER DEFAULT 0,
    test_hs             INTEGER DEFAULT 0,
    test_bat_avg        REAL    DEFAULT 0.0,
    test_centuries      INTEGER DEFAULT 0,
    test_fifties        INTEGER DEFAULT 0,
    test_fours          INTEGER DEFAULT 0,
    test_sixes          INTEGER DEFAULT 0,
    test_not_outs       INTEGER DEFAULT 0,
    test_innings_bowl   INTEGER DEFAULT 0,
    test_overs          REAL    DEFAULT 0.0,
    test_wickets        INTEGER DEFAULT 0,
    test_runs_given     INTEGER DEFAULT 0,
    test_bowl_avg       REAL    DEFAULT 0.0,
    test_economy        REAL    DEFAULT 0.0,
    test_sr_bowl        REAL    DEFAULT 0.0,
    test_best_bowling   TEXT    DEFAULT '0/0',
    test_five_wkts      INTEGER DEFAULT 0,
    test_ten_wkts       INTEGER DEFAULT 0,
    test_catches        INTEGER DEFAULT 0,
    test_stumpings      INTEGER DEFAULT 0,
    -- ODI career numeric stats
    odi_matches         INTEGER DEFAULT 0,
    odi_innings_bat     INTEGER DEFAULT 0,
    odi_runs            INTEGER DEFAULT 0,
    odi_hs              INTEGER DEFAULT 0,
    odi_bat_avg         REAL    DEFAULT 0.0,
    odi_strike_rate     REAL    DEFAULT 0.0,
    odi_centuries       INTEGER DEFAULT 0,
    odi_fifties         INTEGER DEFAULT 0,
    odi_fours           INTEGER DEFAULT 0,
    odi_sixes           INTEGER DEFAULT 0,
    odi_not_outs        INTEGER DEFAULT 0,
    odi_innings_bowl    INTEGER DEFAULT 0,
    odi_overs           REAL    DEFAULT 0.0,
    odi_wickets         INTEGER DEFAULT 0,
    odi_runs_given      INTEGER DEFAULT 0,
    odi_bowl_avg        REAL    DEFAULT 0.0,
    odi_economy         REAL    DEFAULT 0.0,
    odi_sr_bowl         REAL    DEFAULT 0.0,
    odi_best_bowling    TEXT    DEFAULT '0/0',
    odi_five_wkts       INTEGER DEFAULT 0,
    odi_catches         INTEGER DEFAULT 0,
    odi_stumpings       INTEGER DEFAULT 0,
    -- T20I career numeric stats
    t20i_matches        INTEGER DEFAULT 0,
    t20i_innings_bat    INTEGER DEFAULT 0,
    t20i_runs           INTEGER DEFAULT 0,
    t20i_hs             INTEGER DEFAULT 0,
    t20i_bat_avg        REAL    DEFAULT 0.0,
    t20i_strike_rate    REAL    DEFAULT 0.0,
    t20i_fifties        INTEGER DEFAULT 0,
    t20i_fours          INTEGER DEFAULT 0,
    t20i_sixes          INTEGER DEFAULT 0,
    t20i_not_outs       INTEGER DEFAULT 0,
    t20i_innings_bowl   INTEGER DEFAULT 0,
    t20i_overs          REAL    DEFAULT 0.0,
    t20i_wickets        INTEGER DEFAULT 0,
    t20i_runs_given     INTEGER DEFAULT 0,
    t20i_bowl_avg       REAL    DEFAULT 0.0,
    t20i_economy        REAL    DEFAULT 0.0,
    t20i_sr_bowl        REAL    DEFAULT 0.0,
    t20i_best_bowling   TEXT    DEFAULT '0/0',
    t20i_catches        INTEGER DEFAULT 0,
    t20i_stumpings      INTEGER DEFAULT 0,
    updated_at          DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_players_role      ON players(role);
CREATE INDEX IF NOT EXISTS idx_players_active    ON players(is_active);
CREATE INDEX IF NOT EXISTS idx_players_debut_yr  ON players(debut_year);

-- ============================================================
-- 6. MATCHES — all international matches
-- ============================================================
CREATE TABLE IF NOT EXISTS matches (
    match_id            INTEGER PRIMARY KEY,
    format_id           INTEGER NOT NULL,
    series_name         TEXT,
    match_number        INTEGER,        -- in the series
    match_type          TEXT DEFAULT 'match', -- match|final|semi|quarter
    date                DATE    NOT NULL,
    start_time          TIME,
    venue_id            INTEGER,
    opponent_id         INTEGER NOT NULL,
    is_home             INTEGER DEFAULT 1, -- 1=home, 0=away, 2=neutral
    toss_winner         TEXT,           -- 'BAN' or opponent abbreviation
    toss_decision       TEXT,           -- bat|field
    result              TEXT,           -- won|lost|draw|tie|no_result|abandoned
    win_margin          INTEGER,
    win_type            TEXT,           -- runs|wickets|innings|tie|draw|dls
    -- Bangladesh innings (first)
    ban_innings1_runs   INTEGER DEFAULT 0,
    ban_innings1_wkts   INTEGER DEFAULT 0,
    ban_innings1_overs  REAL    DEFAULT 0.0,
    ban_innings1_extras INTEGER DEFAULT 0,
    -- Bangladesh innings (second — Tests only)
    ban_innings2_runs   INTEGER,
    ban_innings2_wkts   INTEGER,
    ban_innings2_overs  REAL,
    ban_innings2_extras INTEGER,
    -- Opponent innings (first)
    opp_innings1_runs   INTEGER DEFAULT 0,
    opp_innings1_wkts   INTEGER DEFAULT 0,
    opp_innings1_overs  REAL    DEFAULT 0.0,
    opp_innings1_extras INTEGER DEFAULT 0,
    -- Opponent innings (second — Tests only)
    opp_innings2_runs   INTEGER,
    opp_innings2_wkts   INTEGER,
    opp_innings2_overs  REAL,
    opp_innings2_extras INTEGER,
    -- Match context
    is_day_night        INTEGER DEFAULT 0,
    is_neutral          INTEGER DEFAULT 0,
    is_world_cup        INTEGER DEFAULT 0,
    tournament          TEXT,           -- ICC World Cup 2023 | Asia Cup 2023 etc
    status              TEXT DEFAULT 'completed', -- scheduled|live|completed|abandoned
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(format_id)   REFERENCES formats(format_id),
    FOREIGN KEY(venue_id)    REFERENCES venues(venue_id),
    FOREIGN KEY(opponent_id) REFERENCES countries(country_id)
);

CREATE INDEX IF NOT EXISTS idx_matches_format   ON matches(format_id);
CREATE INDEX IF NOT EXISTS idx_matches_date     ON matches(date);
CREATE INDEX IF NOT EXISTS idx_matches_opponent ON matches(opponent_id);
CREATE INDEX IF NOT EXISTS idx_matches_result   ON matches(result);

-- ============================================================
-- 7. PLAYER MATCH PERFORMANCES (per match, per innings)
-- ============================================================
CREATE TABLE IF NOT EXISTS performances (
    perf_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    match_id        INTEGER NOT NULL,
    player_id       INTEGER NOT NULL,
    innings_number  INTEGER NOT NULL,   -- 1, 2, 3, 4
    team            TEXT    DEFAULT 'BAN',
    -- Batting
    runs_scored     INTEGER,            -- NULL = did not bat
    balls_faced     INTEGER DEFAULT 0,
    fours           INTEGER DEFAULT 0,
    sixes           INTEGER DEFAULT 0,
    strike_rate     REAL    DEFAULT 0.0,
    not_out         INTEGER DEFAULT 0,
    batting_position INTEGER,           -- 1-11
    -- Bowling
    overs_bowled    REAL    DEFAULT 0.0,
    wickets_taken   INTEGER DEFAULT 0,
    runs_conceded   INTEGER DEFAULT 0,
    economy_rate    REAL    DEFAULT 0.0,
    maidens         INTEGER DEFAULT 0,
    wides           INTEGER DEFAULT 0,
    no_balls        INTEGER DEFAULT 0,
    -- Fielding
    catches_taken   INTEGER DEFAULT 0,
    stumpings       INTEGER DEFAULT 0,
    run_outs        INTEGER DEFAULT 0,
    -- Milestone flags (computed)
    is_duck         INTEGER DEFAULT 0,
    is_fifty        INTEGER DEFAULT 0,
    is_century      INTEGER DEFAULT 0,
    is_double_cent  INTEGER DEFAULT 0,
    is_triple_cent  INTEGER DEFAULT 0,
    is_three_wkts   INTEGER DEFAULT 0,
    is_five_wkts    INTEGER DEFAULT 0,
    is_ten_wkts     INTEGER DEFAULT 0,  -- match (Tests)
    UNIQUE(match_id, player_id, innings_number),
    FOREIGN KEY(match_id)  REFERENCES matches(match_id),
    FOREIGN KEY(player_id) REFERENCES players(player_id)
);

CREATE INDEX IF NOT EXISTS idx_perf_match   ON performances(match_id);
CREATE INDEX IF NOT EXISTS idx_perf_player  ON performances(player_id);
CREATE INDEX IF NOT EXISTS idx_perf_innings ON performances(innings_number);

-- ============================================================
-- 8. SERIES / TOURNAMENTS
-- ============================================================
CREATE TABLE IF NOT EXISTS series (
    series_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT    NOT NULL,
    format_id       INTEGER NOT NULL,
    year            INTEGER NOT NULL,
    host_country    TEXT,
    opponent        TEXT,               -- NULL for multi-team tournaments
    is_bilateral    INTEGER DEFAULT 1,  -- 1=bilateral, 0=tournament
    is_home         INTEGER DEFAULT 1,
    total_matches   INTEGER DEFAULT 0,
    ban_wins        INTEGER DEFAULT 0,
    ban_losses      INTEGER DEFAULT 0,
    ban_draws       INTEGER DEFAULT 0,
    ban_no_results  INTEGER DEFAULT 0,
    series_result   TEXT,               -- 'won'|'lost'|'drawn'|'shared'
    FOREIGN KEY(format_id) REFERENCES formats(format_id)
);

CREATE INDEX IF NOT EXISTS idx_series_year   ON series(year);
CREATE INDEX IF NOT EXISTS idx_series_format ON series(format_id);

-- ============================================================
-- 9. AGGREGATE STATS BY FORMAT (pre-computed for fast API)
-- ============================================================
CREATE TABLE IF NOT EXISTS team_format_stats (
    stat_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    format_id       INTEGER NOT NULL,
    year            INTEGER,            -- NULL = all-time
    matches         INTEGER DEFAULT 0,
    won             INTEGER DEFAULT 0,
    lost            INTEGER DEFAULT 0,
    drawn           INTEGER DEFAULT 0,
    tied            INTEGER DEFAULT 0,
    no_results      INTEGER DEFAULT 0,
    win_pct         REAL    DEFAULT 0.0,
    runs_scored     INTEGER DEFAULT 0,
    runs_conceded   INTEGER DEFAULT 0,
    wickets_taken   INTEGER DEFAULT 0,
    wickets_lost    INTEGER DEFAULT 0,
    highest_total   INTEGER DEFAULT 0,
    lowest_total    INTEGER DEFAULT 0,
    highest_vs      TEXT,
    lowest_vs       TEXT,
    UNIQUE(format_id, year),
    FOREIGN KEY(format_id) REFERENCES formats(format_id)
);

-- ============================================================
-- 10. RECORDS (top numeric achievements)
-- ============================================================
CREATE TABLE IF NOT EXISTS records (
    record_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    format_id       INTEGER NOT NULL,
    category        TEXT    NOT NULL,   -- batting|bowling|fielding|team
    record_type     TEXT    NOT NULL,   -- highest_score|best_bowling|most_runs etc
    player_id       INTEGER,            -- NULL for team records
    numeric_value   REAL    NOT NULL,   -- the actual number
    against_country TEXT,
    venue_id        INTEGER,
    match_id        INTEGER,
    match_date      DATE,
    extra_info      TEXT,               -- e.g. "144* off 152 balls" — no narrative
    FOREIGN KEY(format_id)  REFERENCES formats(format_id),
    FOREIGN KEY(player_id)  REFERENCES players(player_id),
    FOREIGN KEY(venue_id)   REFERENCES venues(venue_id),
    FOREIGN KEY(match_id)   REFERENCES matches(match_id)
);

-- ============================================================
-- 11. HEAD-TO-HEAD vs OPPONENTS
-- ============================================================
CREATE TABLE IF NOT EXISTS head_to_head (
    h2h_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    format_id       INTEGER NOT NULL,
    opponent_id     INTEGER NOT NULL,
    matches         INTEGER DEFAULT 0,
    ban_wins        INTEGER DEFAULT 0,
    ban_losses      INTEGER DEFAULT 0,
    draws           INTEGER DEFAULT 0,
    ties            INTEGER DEFAULT 0,
    no_results      INTEGER DEFAULT 0,
    ban_runs_total  INTEGER DEFAULT 0,
    opp_runs_total  INTEGER DEFAULT 0,
    ban_wkts_total  INTEGER DEFAULT 0,
    opp_wkts_total  INTEGER DEFAULT 0,
    first_match_date DATE,
    last_match_date  DATE,
    UNIQUE(format_id, opponent_id),
    FOREIGN KEY(format_id)   REFERENCES formats(format_id),
    FOREIGN KEY(opponent_id) REFERENCES countries(country_id)
);

-- ============================================================
-- 12. RANKINGS HISTORY (ICC numeric rankings over time)
-- ============================================================
CREATE TABLE IF NOT EXISTS rankings_history (
    rank_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    format_id       INTEGER NOT NULL,
    ranking_type    TEXT    NOT NULL,   -- team|batting|bowling|allrounder
    player_id       INTEGER,            -- NULL for team ranking
    rank_position   INTEGER NOT NULL,
    rating_points   INTEGER NOT NULL,
    recorded_date   DATE    NOT NULL,
    FOREIGN KEY(format_id)  REFERENCES formats(format_id),
    FOREIGN KEY(player_id)  REFERENCES players(player_id)
);

CREATE INDEX IF NOT EXISTS idx_rank_date   ON rankings_history(recorded_date);
CREATE INDEX IF NOT EXISTS idx_rank_player ON rankings_history(player_id);

-- ============================================================
-- 13. WORLD CUP / TOURNAMENT RESULTS
-- ============================================================
CREATE TABLE IF NOT EXISTS tournament_results (
    tr_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    tournament_name TEXT    NOT NULL,
    format_id       INTEGER NOT NULL,
    year            INTEGER NOT NULL,
    host_country    TEXT,
    ban_stage       TEXT,               -- group|super8|semifinal|final|champion
    ban_matches     INTEGER DEFAULT 0,
    ban_wins        INTEGER DEFAULT 0,
    ban_losses      INTEGER DEFAULT 0,
    ban_no_results  INTEGER DEFAULT 0,
    ban_runs_total  INTEGER DEFAULT 0,
    ban_wkts_lost   INTEGER DEFAULT 0,
    opp_runs_total  INTEGER DEFAULT 0,
    opp_wkts_lost   INTEGER DEFAULT 0,
    FOREIGN KEY(format_id) REFERENCES formats(format_id)
);

-- ============================================================
-- 14. AI PREDICTIONS (premium)
-- ============================================================
CREATE TABLE IF NOT EXISTS match_predictions (
    pred_id             INTEGER PRIMARY KEY AUTOINCREMENT,
    match_id            INTEGER,
    format_id           INTEGER NOT NULL,
    opponent_id         INTEGER NOT NULL,
    predicted_result    TEXT,           -- won|lost|draw
    ban_win_probability REAL    DEFAULT 0.0,
    predicted_ban_score INTEGER,
    predicted_opp_score INTEGER,
    predicted_top_scorer_id   INTEGER,
    predicted_top_wicket_id   INTEGER,
    model_version       TEXT    DEFAULT '1.0',
    confidence          REAL    DEFAULT 0.0,
    features_used       TEXT,
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(format_id)             REFERENCES formats(format_id),
    FOREIGN KEY(opponent_id)           REFERENCES countries(country_id),
    FOREIGN KEY(predicted_top_scorer_id)  REFERENCES players(player_id),
    FOREIGN KEY(predicted_top_wicket_id)  REFERENCES players(player_id)
);

-- ============================================================
-- 15. API SUBSCRIPTIONS & PAYMENTS
-- ============================================================
CREATE TABLE IF NOT EXISTS subscriptions (
    sub_id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id             INTEGER NOT NULL,
    plan                TEXT    NOT NULL, -- enterprise|pro|starter|trial
    payment_gateway     TEXT,             -- bcash|nagad|bank_transfer|invoice
    payment_reference   TEXT    UNIQUE,
    amount_bdt          REAL    DEFAULT 0.0,
    status              TEXT    DEFAULT 'pending',
    calls_per_day       INTEGER DEFAULT 0,
    start_date          DATE,
    expiry_date         DATE,
    auto_renew          INTEGER DEFAULT 0,
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(user_id)
);

-- ============================================================
-- 16. API KEY APPLICATIONS (gated access workflow)
-- ============================================================
CREATE TABLE IF NOT EXISTS api_applications (
    app_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT    NOT NULL,
    email           TEXT    NOT NULL,
    company         TEXT,
    use_case        TEXT    NOT NULL,   -- what they will build
    requested_plan  TEXT    NOT NULL,
    status          TEXT    DEFAULT 'pending', -- pending|approved|rejected
    rejection_reason TEXT,
    reviewed_by     INTEGER,
    reviewed_at     DATETIME,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(reviewed_by) REFERENCES users(user_id)
);

-- ============================================================
-- 17. AUDIT LOG
-- ============================================================
CREATE TABLE IF NOT EXISTS api_request_log (
    log_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER,
    api_key     TEXT,
    endpoint    TEXT    NOT NULL,
    method      TEXT    NOT NULL,
    status_code INTEGER,
    response_ms INTEGER,
    ip_address  TEXT,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_log_user ON api_request_log(user_id);
CREATE INDEX IF NOT EXISTS idx_log_time ON api_request_log(created_at);

-- ============================================================
-- 18. VIEWS
-- ============================================================

-- Bangladesh Test career leaders
CREATE VIEW IF NOT EXISTS v_test_batting_leaders AS
SELECT player_id, name, test_matches, test_runs, test_hs,
       ROUND(test_bat_avg,2) as avg,
       test_centuries, test_fifties, test_not_outs
FROM players
WHERE test_matches > 0
ORDER BY test_runs DESC;

-- ODI career leaders
CREATE VIEW IF NOT EXISTS v_odi_batting_leaders AS
SELECT player_id, name, odi_matches, odi_runs, odi_hs,
       ROUND(odi_bat_avg,2) as avg,
       ROUND(odi_strike_rate,1) as sr,
       odi_centuries, odi_fifties
FROM players
WHERE odi_matches > 0
ORDER BY odi_runs DESC;

-- T20I career leaders
CREATE VIEW IF NOT EXISTS v_t20i_batting_leaders AS
SELECT player_id, name, t20i_matches, t20i_runs, t20i_hs,
       ROUND(t20i_bat_avg,2) as avg,
       ROUND(t20i_strike_rate,1) as sr,
       t20i_fifties, t20i_sixes
FROM players
WHERE t20i_matches > 0
ORDER BY t20i_runs DESC;

-- Top wicket takers — all formats
CREATE VIEW IF NOT EXISTS v_bowling_leaders AS
SELECT player_id, name,
       test_wickets, ROUND(test_bowl_avg,2) as test_avg, test_economy,
       odi_wickets,  ROUND(odi_bowl_avg,2)  as odi_avg,  odi_economy,
       t20i_wickets, ROUND(t20i_bowl_avg,2) as t20i_avg, t20i_economy,
       (test_wickets + odi_wickets + t20i_wickets) as total_wickets
FROM players
WHERE (test_wickets + odi_wickets + t20i_wickets) > 0
ORDER BY total_wickets DESC;

-- Win/loss record vs each opponent
CREATE VIEW IF NOT EXISTS v_win_loss_by_opponent AS
SELECT
    c.name as opponent, c.abbreviation,
    f.code as format,
    h.matches, h.ban_wins, h.ban_losses, h.draws,
    ROUND(CAST(h.ban_wins AS FLOAT) / NULLIF(h.matches,0) * 100, 1) as win_pct
FROM head_to_head h
JOIN countries c ON h.opponent_id = c.country_id
JOIN formats   f ON h.format_id   = f.format_id
ORDER BY h.matches DESC;

-- ============================================================
-- 19. TRIGGERS
-- ============================================================

-- Auto-compute milestone flags on performance insert
CREATE TRIGGER IF NOT EXISTS trg_perf_milestones
AFTER INSERT ON performances
WHEN NEW.runs_scored IS NOT NULL
BEGIN
    UPDATE performances SET
        is_duck       = CASE WHEN NEW.runs_scored = 0 AND NEW.not_out = 0 THEN 1 ELSE 0 END,
        is_fifty      = CASE WHEN NEW.runs_scored >= 50  AND NEW.runs_scored < 100  THEN 1 ELSE 0 END,
        is_century    = CASE WHEN NEW.runs_scored >= 100 AND NEW.runs_scored < 200  THEN 1 ELSE 0 END,
        is_double_cent= CASE WHEN NEW.runs_scored >= 200 AND NEW.runs_scored < 300  THEN 1 ELSE 0 END,
        is_triple_cent= CASE WHEN NEW.runs_scored >= 300 THEN 1 ELSE 0 END,
        is_three_wkts = CASE WHEN NEW.wickets_taken >= 3 AND NEW.wickets_taken < 5  THEN 1 ELSE 0 END,
        is_five_wkts  = CASE WHEN NEW.wickets_taken >= 5 THEN 1 ELSE 0 END,
        strike_rate   = CASE WHEN NEW.balls_faced > 0 THEN ROUND(CAST(NEW.runs_scored AS FLOAT)/NEW.balls_faced*100,2) ELSE 0 END,
        economy_rate  = CASE WHEN NEW.overs_bowled > 0 THEN ROUND(CAST(NEW.runs_conceded AS FLOAT)/NEW.overs_bowled,2) ELSE 0 END
    WHERE perf_id = NEW.perf_id;
END;

-- Auto-update head_to_head after a match is inserted
CREATE TRIGGER IF NOT EXISTS trg_update_h2h
AFTER INSERT ON matches
WHEN NEW.status = 'completed'
BEGIN
    INSERT INTO head_to_head(format_id, opponent_id, matches, ban_wins, ban_losses, draws, ties, no_results, first_match_date, last_match_date)
    VALUES (NEW.format_id, NEW.opponent_id, 1,
        CASE WHEN NEW.result='won'       THEN 1 ELSE 0 END,
        CASE WHEN NEW.result='lost'      THEN 1 ELSE 0 END,
        CASE WHEN NEW.result='draw'      THEN 1 ELSE 0 END,
        CASE WHEN NEW.result='tie'       THEN 1 ELSE 0 END,
        CASE WHEN NEW.result='no_result' THEN 1 ELSE 0 END,
        NEW.date, NEW.date)
    ON CONFLICT(format_id, opponent_id) DO UPDATE SET
        matches     = matches + 1,
        ban_wins    = ban_wins    + CASE WHEN NEW.result='won'       THEN 1 ELSE 0 END,
        ban_losses  = ban_losses  + CASE WHEN NEW.result='lost'      THEN 1 ELSE 0 END,
        draws       = draws       + CASE WHEN NEW.result='draw'      THEN 1 ELSE 0 END,
        ties        = ties        + CASE WHEN NEW.result='tie'       THEN 1 ELSE 0 END,
        no_results  = no_results  + CASE WHEN NEW.result='no_result' THEN 1 ELSE 0 END,
        last_match_date = NEW.date;
END;
