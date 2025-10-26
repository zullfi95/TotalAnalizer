-- Football Prediction Database Initialization
-- Создание таблиц и индексов для системы прогнозирования футбола

-- Включаем расширения
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Создаем таблицы
CREATE TABLE IF NOT EXISTS teams (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    league VARCHAR(100),
    country VARCHAR(100),
    api_team_id VARCHAR(50),
    logo_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS matches (
    id SERIAL PRIMARY KEY,
    api_match_id VARCHAR(50) UNIQUE,
    home_team_id INTEGER REFERENCES teams(id),
    away_team_id INTEGER REFERENCES teams(id),
    home_team_name VARCHAR(255) NOT NULL,
    away_team_name VARCHAR(255) NOT NULL,
    league VARCHAR(100),
    season VARCHAR(20),
    match_date TIMESTAMP NOT NULL,
    venue VARCHAR(255),
    status VARCHAR(50) DEFAULT 'scheduled',
    home_score INTEGER,
    away_score INTEGER,
    home_odds DECIMAL(5,2),
    draw_odds DECIMAL(5,2),
    away_odds DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS predictions (
    id SERIAL PRIMARY KEY,
    match_id INTEGER REFERENCES matches(id),
    model_type VARCHAR(50) NOT NULL,
    home_win_prob DECIMAL(5,4) NOT NULL,
    draw_prob DECIMAL(5,4) NOT NULL,
    away_win_prob DECIMAL(5,4) NOT NULL,
    predicted_outcome VARCHAR(20) NOT NULL,
    confidence DECIMAL(5,4) NOT NULL,
    model_version VARCHAR(50),
    features JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS team_stats (
    id SERIAL PRIMARY KEY,
    team_id INTEGER REFERENCES teams(id),
    season VARCHAR(20),
    league VARCHAR(100),
    matches_played INTEGER DEFAULT 0,
    wins INTEGER DEFAULT 0,
    draws INTEGER DEFAULT 0,
    losses INTEGER DEFAULT 0,
    goals_for INTEGER DEFAULT 0,
    goals_against INTEGER DEFAULT 0,
    points INTEGER DEFAULT 0,
    home_wins INTEGER DEFAULT 0,
    home_draws INTEGER DEFAULT 0,
    home_losses INTEGER DEFAULT 0,
    away_wins INTEGER DEFAULT 0,
    away_draws INTEGER DEFAULT 0,
    away_losses INTEGER DEFAULT 0,
    form_last_5 VARCHAR(5),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS head_to_head (
    id SERIAL PRIMARY KEY,
    home_team_id INTEGER REFERENCES teams(id),
    away_team_id INTEGER REFERENCES teams(id),
    total_matches INTEGER DEFAULT 0,
    home_wins INTEGER DEFAULT 0,
    draws INTEGER DEFAULT 0,
    away_wins INTEGER DEFAULT 0,
    last_meeting_date TIMESTAMP,
    last_meeting_result VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Создаем индексы для производительности
CREATE INDEX IF NOT EXISTS idx_matches_date ON matches(match_date);
CREATE INDEX IF NOT EXISTS idx_matches_teams ON matches(home_team_id, away_team_id);
CREATE INDEX IF NOT EXISTS idx_matches_league ON matches(league);
CREATE INDEX IF NOT EXISTS idx_matches_status ON matches(status);
CREATE INDEX IF NOT EXISTS idx_teams_name ON teams(name);
CREATE INDEX IF NOT EXISTS idx_teams_league ON teams(league);
CREATE INDEX IF NOT EXISTS idx_predictions_match ON predictions(match_id);
CREATE INDEX IF NOT EXISTS idx_team_stats_team_season ON team_stats(team_id, season);
CREATE INDEX IF NOT EXISTS idx_head_to_head_teams ON head_to_head(home_team_id, away_team_id);

-- Создаем индексы для полнотекстового поиска
CREATE INDEX IF NOT EXISTS idx_teams_name_trgm ON teams USING gin(name gin_trgm_ops);
CREATE INDEX IF NOT EXISTS idx_matches_teams_trgm ON matches USING gin(home_team_name gin_trgm_ops);
CREATE INDEX IF NOT EXISTS idx_matches_teams_trgm2 ON matches USING gin(away_team_name gin_trgm_ops);

-- Создаем функции для обновления updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Создаем триггеры для автоматического обновления updated_at
CREATE TRIGGER update_teams_updated_at BEFORE UPDATE ON teams
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_matches_updated_at BEFORE UPDATE ON matches
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_team_stats_updated_at BEFORE UPDATE ON team_stats
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_head_to_head_updated_at BEFORE UPDATE ON head_to_head
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Вставляем базовые данные команд Лиги Чемпионов
INSERT INTO teams (name, league, country) VALUES
-- Premier League
('Liverpool', 'Premier League', 'England'),
('Arsenal', 'Premier League', 'England'),
('Manchester City', 'Premier League', 'England'),
('Chelsea', 'Premier League', 'England'),
('Newcastle', 'Premier League', 'England'),
('Tottenham', 'Premier League', 'England'),

-- La Liga
('Barcelona', 'La Liga', 'Spain'),
('Real Madrid', 'La Liga', 'Spain'),
('Atletico Madrid', 'La Liga', 'Spain'),
('Athletic Bilbao', 'La Liga', 'Spain'),
('Villarreal', 'La Liga', 'Spain'),

-- Serie A
('Napoli', 'Serie A', 'Italy'),
('Inter Milan', 'Serie A', 'Italy'),
('Atalanta', 'Serie A', 'Italy'),
('Juventus', 'Serie A', 'Italy'),

-- Bundesliga
('Bayern Munich', 'Bundesliga', 'Germany'),
('Bayer Leverkusen', 'Bundesliga', 'Germany'),
('Eintracht Frankfurt', 'Bundesliga', 'Germany'),
('Borussia Dortmund', 'Bundesliga', 'Germany'),

-- Ligue 1
('Paris Saint-Germain', 'Ligue 1', 'France'),
('Olympique Marseille', 'Ligue 1', 'France'),
('Monaco', 'Ligue 1', 'France'),

-- Other leagues
('PSV Eindhoven', 'Eredivisie', 'Netherlands'),
('Ajax', 'Eredivisie', 'Netherlands'),
('Sporting CP', 'Primeira Liga', 'Portugal'),
('Benfica', 'Primeira Liga', 'Portugal'),
('Union Saint-Gilloise', 'Pro League', 'Belgium'),
('Club Brugge', 'Pro League', 'Belgium'),
('Galatasaray', 'Süper Lig', 'Turkey'),
('Slavia Prague', 'Fortuna Liga', 'Czech Republic'),
('Olympiacos', 'Super League', 'Greece'),
('Bodo/Glimt', 'Eliteserien', 'Norway'),
('Copenhagen', 'Superligaen', 'Denmark'),
('Kairat', 'Premier League', 'Kazakhstan'),
('Pafos', 'First Division', 'Cyprus'),
('Qarabag', 'Premier League', 'Azerbaijan')
ON CONFLICT (name) DO NOTHING;

-- Создаем представления для удобства
CREATE OR REPLACE VIEW upcoming_matches AS
SELECT 
    m.id,
    m.api_match_id,
    m.home_team_name,
    m.away_team_name,
    m.league,
    m.match_date,
    m.venue,
    m.status,
    m.home_score,
    m.away_score,
    ht.name as home_team_full_name,
    at.name as away_team_full_name
FROM matches m
LEFT JOIN teams ht ON m.home_team_id = ht.id
LEFT JOIN teams at ON m.away_team_id = at.id
WHERE m.match_date >= CURRENT_DATE
ORDER BY m.match_date ASC;

CREATE OR REPLACE VIEW team_standings AS
SELECT 
    t.id,
    t.name,
    t.league,
    ts.season,
    ts.matches_played,
    ts.wins,
    ts.draws,
    ts.losses,
    ts.goals_for,
    ts.goals_against,
    ts.points,
    ROUND((ts.points::DECIMAL / (ts.matches_played * 3)) * 100, 2) as points_percentage,
    ts.form_last_5
FROM teams t
JOIN team_stats ts ON t.id = ts.team_id
WHERE ts.season = '2024-25'
ORDER BY ts.points DESC, (ts.goals_for - ts.goals_against) DESC;

-- Создаем функцию для получения статистики команды
CREATE OR REPLACE FUNCTION get_team_stats(team_name_param VARCHAR)
RETURNS TABLE (
    team_name VARCHAR,
    league VARCHAR,
    matches_played INTEGER,
    wins INTEGER,
    draws INTEGER,
    losses INTEGER,
    goals_for INTEGER,
    goals_against INTEGER,
    points INTEGER,
    form_last_5 VARCHAR
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        t.name,
        t.league,
        ts.matches_played,
        ts.wins,
        ts.draws,
        ts.losses,
        ts.goals_for,
        ts.goals_against,
        ts.points,
        ts.form_last_5
    FROM teams t
    JOIN team_stats ts ON t.id = ts.team_id
    WHERE t.name ILIKE '%' || team_name_param || '%'
    AND ts.season = '2024-25'
    ORDER BY ts.points DESC;
END;
$$ LANGUAGE plpgsql;

-- Создаем функцию для получения head-to-head статистики
CREATE OR REPLACE FUNCTION get_head_to_head(home_team_param VARCHAR, away_team_param VARCHAR)
RETURNS TABLE (
    home_team VARCHAR,
    away_team VARCHAR,
    total_matches INTEGER,
    home_wins INTEGER,
    draws INTEGER,
    away_wins INTEGER,
    last_meeting_date TIMESTAMP,
    last_meeting_result VARCHAR
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        ht.name,
        at.name,
        h2h.total_matches,
        h2h.home_wins,
        h2h.draws,
        h2h.away_wins,
        h2h.last_meeting_date,
        h2h.last_meeting_result
    FROM head_to_head h2h
    JOIN teams ht ON h2h.home_team_id = ht.id
    JOIN teams at ON h2h.away_team_id = at.id
    WHERE ht.name ILIKE '%' || home_team_param || '%'
    AND at.name ILIKE '%' || away_team_param || '%';
END;
$$ LANGUAGE plpgsql;
