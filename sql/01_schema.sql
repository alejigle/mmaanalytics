-- MMA Analytics Dashboard: dimensional schema
-- Compatible with DuckDB/PostgreSQL-style SQL with minor type adjustments if needed.

CREATE TABLE dim_fighters (
    fighter_key INTEGER PRIMARY KEY,
    fighter_id VARCHAR NOT NULL UNIQUE,
    fighter_name VARCHAR NOT NULL,
    nickname VARCHAR,
    country VARCHAR,
    stance VARCHAR,
    height_cm INTEGER,
    reach_cm INTEGER,
    birth_date DATE
);

CREATE TABLE dim_events (
    event_key INTEGER PRIMARY KEY,
    event_id VARCHAR NOT NULL UNIQUE,
    event_name VARCHAR NOT NULL,
    event_date DATE NOT NULL,
    event_year INTEGER,
    event_month INTEGER,
    event_type VARCHAR
);

CREATE TABLE dim_weight_classes (
    weight_class_key INTEGER PRIMARY KEY,
    weight_class VARCHAR NOT NULL UNIQUE,
    gender VARCHAR,
    upper_limit_lbs INTEGER,
    upper_limit_kg DECIMAL(6, 2)
);

CREATE TABLE dim_methods (
    method_key INTEGER PRIMARY KEY,
    method_id VARCHAR NOT NULL UNIQUE,
    method VARCHAR NOT NULL,
    method_group VARCHAR NOT NULL,
    is_finish_method BOOLEAN NOT NULL
);

CREATE TABLE dim_locations (
    location_key INTEGER PRIMARY KEY,
    location_id VARCHAR NOT NULL UNIQUE,
    location_text VARCHAR NOT NULL,
    city VARCHAR,
    state_region VARCHAR,
    country VARCHAR,
    latitude DECIMAL(9, 6),
    longitude DECIMAL(9, 6)
);

CREATE TABLE fact_fights (
    fight_id VARCHAR PRIMARY KEY,
    event_key INTEGER NOT NULL REFERENCES dim_events(event_key),
    location_key INTEGER NOT NULL REFERENCES dim_locations(location_key),
    weight_class_key INTEGER NOT NULL REFERENCES dim_weight_classes(weight_class_key),
    method_key INTEGER NOT NULL REFERENCES dim_methods(method_key),
    red_fighter_key INTEGER NOT NULL REFERENCES dim_fighters(fighter_key),
    blue_fighter_key INTEGER NOT NULL REFERENCES dim_fighters(fighter_key),
    winner_fighter_key INTEGER REFERENCES dim_fighters(fighter_key),
    loser_fighter_key INTEGER REFERENCES dim_fighters(fighter_key),
    result VARCHAR NOT NULL,
    is_title_fight BOOLEAN NOT NULL,
    is_finish BOOLEAN NOT NULL,
    is_ko BOOLEAN NOT NULL,
    is_submission BOOLEAN NOT NULL,
    is_decision BOOLEAN NOT NULL,
    finish_round INTEGER,
    finish_time_seconds INTEGER,
    elapsed_seconds INTEGER,
    scheduled_rounds INTEGER,
    scheduled_seconds INTEGER,
    red_sig_strikes_landed INTEGER,
    red_sig_strikes_attempted INTEGER,
    blue_sig_strikes_landed INTEGER,
    blue_sig_strikes_attempted INTEGER,
    red_takedowns_landed INTEGER,
    red_takedowns_attempted INTEGER,
    blue_takedowns_landed INTEGER,
    blue_takedowns_attempted INTEGER,
    red_control_seconds INTEGER,
    blue_control_seconds INTEGER,
    total_sig_strikes_landed INTEGER,
    total_sig_strikes_attempted INTEGER,
    total_takedowns_landed INTEGER,
    total_takedowns_attempted INTEGER
);

CREATE TABLE mart_fighter_fight_results (
    fight_id VARCHAR NOT NULL REFERENCES fact_fights(fight_id),
    event_key INTEGER NOT NULL REFERENCES dim_events(event_key),
    event_date DATE NOT NULL,
    fighter_key INTEGER NOT NULL REFERENCES dim_fighters(fighter_key),
    opponent_key INTEGER NOT NULL REFERENCES dim_fighters(fighter_key),
    weight_class_key INTEGER NOT NULL REFERENCES dim_weight_classes(weight_class_key),
    method_key INTEGER NOT NULL REFERENCES dim_methods(method_key),
    corner VARCHAR NOT NULL,
    is_winner BOOLEAN NOT NULL,
    is_loser BOOLEAN NOT NULL,
    is_draw_or_nc BOOLEAN NOT NULL,
    is_title_fight BOOLEAN NOT NULL,
    is_finish_win BOOLEAN NOT NULL,
    is_ko_win BOOLEAN NOT NULL,
    is_submission_win BOOLEAN NOT NULL,
    is_decision_win BOOLEAN NOT NULL,
    sig_strikes_landed INTEGER,
    sig_strikes_attempted INTEGER,
    takedowns_landed INTEGER,
    takedowns_attempted INTEGER,
    control_seconds INTEGER,
    fight_time_minutes DECIMAL(8, 2),
    sig_strikes_per_minute DECIMAL(8, 4),
    takedown_accuracy DECIMAL(8, 4),
    PRIMARY KEY (fight_id, fighter_key)
);

CREATE INDEX idx_fact_fights_event ON fact_fights(event_key);
CREATE INDEX idx_fact_fights_weight ON fact_fights(weight_class_key);
CREATE INDEX idx_fact_fights_method ON fact_fights(method_key);
CREATE INDEX idx_fact_fights_winner ON fact_fights(winner_fighter_key);
CREATE INDEX idx_mart_fighter ON mart_fighter_fight_results(fighter_key);
CREATE INDEX idx_mart_event_date ON mart_fighter_fight_results(event_date);
