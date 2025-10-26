# 🔍 Пошаговый анализ матча

## 📊 **Шаг 1: Запрос к API**

### 🌐 **Внешние API запросы:**

#### **Football-Data.org:**
```http
GET https://api.football-data.org/v4/competitions/{league_id}/matches
Headers:
  X-Auth-Token: {API_KEY}
  User-Agent: Football-Prediction-System/1.0
```

#### **API-Sports:**
```http
GET https://api.sportsdata.io/v3/soccer/scores/json/Schedules/{season}
Headers:
  Ocp-Apim-Subscription-Key: {API_KEY}
```

### 📋 **Получаемые данные:**
```json
{
  "api_match_id": "12345",
  "home_team_name": "Liverpool",
  "away_team_name": "Arsenal", 
  "league": "Premier League",
  "match_date": "2024-01-15T15:00:00Z",
  "venue": "Anfield",
  "status": "SCHEDULED",
  "home_score": null,
  "away_score": null
}
```

## 🧠 **Шаг 2: Feature Engineering (Создание признаков)**

### 📈 **2.1 Общая форма команд (последние 5 матчей):**

#### **Домашняя команда:**
```python
home_form = {
    "matches_played": 5,        # Сыграно матчей
    "wins": 3,                   # Побед
    "draws": 1,                  # Ничьих  
    "losses": 1,                 # Поражений
    "goals_for": 8,              # Забито голов
    "goals_against": 4,          # Пропущено голов
    "points": 10,                # Очки (3*3 + 1*1)
    "avg_goals_for": 1.6,        # Среднее забитых
    "avg_goals_against": 0.8,  # Среднее пропущенных
    "win_rate": 0.6,             # Процент побед
    "form_points": 2.0           # Очки за матч
}
```

#### **Гостевая команда:**
```python
away_form = {
    "matches_played": 5,
    "wins": 2,
    "draws": 2, 
    "losses": 1,
    "goals_for": 6,
    "goals_against": 5,
    "points": 8,
    "avg_goals_for": 1.2,
    "avg_goals_against": 1.0,
    "win_rate": 0.4,
    "form_points": 1.6
}
```

### 🏠 **2.2 Домашняя/выездная форма:**

#### **Домашняя форма (только дома):**
```python
home_home_form = {
    "win_rate": 0.8,             # 80% побед дома
    "avg_goals": 2.1             # 2.1 гола в среднем дома
}
```

#### **Выездная форма (только в гостях):**
```python
away_away_form = {
    "win_rate": 0.3,             # 30% побед в гостях
    "avg_goals": 1.2             # 1.2 гола в среднем в гостях
}
```

### ⚔️ **2.3 Личные встречи (H2H):**

```python
h2h_stats = {
    "total_matches": 10,         # Всего встреч
    "home_wins": 4,              # Побед хозяев
    "draws": 2,                  # Ничьих
    "away_wins": 4,              # Побед гостей
    "home_avg_goals": 1.8,       # Среднее голов хозяев
    "away_avg_goals": 1.6,       # Среднее голов гостей
    "last_meeting": "2023-10-15" # Последняя встреча
}
```

### 📊 **2.4 Разностные признаки:**

```python
features = {
    # Основные признаки
    "home_win_rate": 0.6,
    "home_avg_goals": 1.6,
    "home_form_points": 2.0,
    "away_win_rate": 0.4,
    "away_avg_goals": 1.2,
    "away_form_points": 1.6,
    
    # Домашние/выездные
    "home_home_win_rate": 0.8,
    "home_home_avg_goals": 2.1,
    "away_away_win_rate": 0.3,
    "away_away_avg_goals": 1.2,
    
    # H2H
    "h2h_home_wins": 4,
    "h2h_draws": 2,
    "h2h_away_wins": 4,
    "h2h_home_avg_goals": 1.8,
    "h2h_away_avg_goals": 1.6,
    
    # Разностные
    "attack_strength_diff": 0.4,    # home_avg_goals - away_goals_against
    "defense_strength_diff": -0.2, # away_avg_goals - home_goals_against  
    "form_diff": 0.4,              # home_form - away_form
    "win_rate_diff": 0.2,          # home_win_rate - away_win_rate
}
```

## 🤖 **Шаг 3: ML Модель (XGBoost)**

### 📥 **Входные данные:**
```python
# Массив из ~50 признаков
feature_array = [
    0.6,    # home_win_rate
    1.6,    # home_avg_goals
    2.0,    # home_form_points
    0.4,    # away_win_rate
    1.2,    # away_avg_goals
    1.6,    # away_form_points
    0.8,    # home_home_win_rate
    2.1,    # home_home_avg_goals
    0.3,    # away_away_win_rate
    1.2,    # away_away_avg_goals
    4,      # h2h_home_wins
    2,      # h2h_draws
    4,      # h2h_away_wins
    1.8,    # h2h_home_avg_goals
    1.6,    # h2h_away_avg_goals
    0.4,    # attack_strength_diff
    -0.2,   # defense_strength_diff
    0.4,    # form_diff
    0.2,    # win_rate_diff
    # ... еще ~30 признаков
]
```

### 🎯 **Выходные данные:**
```python
probabilities = model.predict_proba(feature_array)
# Результат: [0.347, 0.196, 0.456]
# П1: 34.7%, X: 19.6%, П2: 45.6%

predicted_outcome = "Away Win"  # Наибольшая вероятность
confidence = 0.456              # 45.6% уверенности
```

## 💾 **Шаг 4: Сохранение в БД**

### 📊 **Таблица XGBoostPrediction:**
```sql
INSERT INTO xgboost_predictions (
    match_id,
    home_win_prob,    -- 0.347
    draw_prob,        -- 0.196  
    away_win_prob,    -- 0.456
    confidence_score  -- 0.456
) VALUES (579, 0.347, 0.196, 0.456, 0.456);
```

## 🔄 **Шаг 5: Отображение в UI**

### 📋 **Таблица матчей:**
```json
{
  "id": 579,
  "home_team_name": "Liverpool",
  "away_team_name": "Arsenal",
  "prediction": {
    "home_win_prob": 0.347,
    "draw_prob": 0.196,
    "away_win_prob": 0.456,
    "predicted_outcome": "Away Win",
    "confidence": 0.456
  }
}
```

## 📊 **Полный цикл данных:**

### 1. **API запрос** → Получение матчей
### 2. **Feature Engineering** → Создание признаков  
### 3. **ML Модель** → Предсказание вероятностей
### 4. **Сохранение в БД** → XGBoostPrediction
### 5. **Отображение** → Таблица с прогнозами

## 🎯 **Ключевые факторы анализа:**

### ✅ **Учитываются:**
- **Форма команд** (последние 5 матчей)
- **Домашние/выездные** преимущества
- **Личные встречи** (H2H)
- **Сила атаки/защиты**
- **Разница в классе** команд

### ❌ **НЕ учитываются:**
- **Травмы игроков**
- **Погодные условия**
- **Мотивация команд**
- **Свежесть игроков**
- **Тактические изменения**

## 🚀 **Производительность:**

- **Время анализа**: ~0.1-0.5 секунды
- **Точность модели**: ~60-70%
- **Кэширование**: 5 минут
- **Экономия API**: 70-80%

Система работает как **эксперт-аналитик**, изучающий все доступные данные! 🧠⚽
