"""
Feature Engineering for Football Match Prediction
Создает признаки для обучения ML модели на основе исторических данных
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List

class FootballFeatureEngineering:
    def __init__(self):
        self.matches_df = None
        
    def load_data(self, filepath: str = "../data/raw_historical_matches.csv"):
        """
        Загружает исторические данные матчей
        """
        try:
            self.matches_df = pd.read_csv(filepath)
            self.matches_df['match_date'] = pd.to_datetime(self.matches_df['match_date'])
            self.matches_df = self.matches_df.sort_values('match_date')
            print(f"✅ Loaded {len(self.matches_df)} matches")
            return True
        except FileNotFoundError:
            print(f"❌ File {filepath} not found. Run data_collector.py first.")
            return False
    
    def calculate_team_form(self, team_name: str, match_date: datetime, n_matches: int = 5, venue: str = "all") -> Dict:
        """
        Вычисляет форму команды за последние N матчей до указанной даты
        """
        # Получаем матчи команды до указанной даты
        team_matches = self.matches_df[
            (
                (self.matches_df['home_team'] == team_name) | 
                (self.matches_df['away_team'] == team_name)
            ) & 
            (self.matches_df['match_date'] < match_date)
        ].copy()
        
        # Фильтруем по месту проведения, если нужно
        if venue == "home":
            team_matches = team_matches[team_matches['home_team'] == team_name]
        elif venue == "away":
            team_matches = team_matches[team_matches['away_team'] == team_name]
        
        # Берем последние N матчей
        recent_matches = team_matches.tail(n_matches)
        
        if len(recent_matches) == 0:
            return {
                "matches_played": 0,
                "wins": 0,
                "draws": 0,
                "losses": 0,
                "goals_for": 0,
                "goals_against": 0,
                "points": 0,
                "avg_goals_for": 0,
                "avg_goals_against": 0,
                "win_rate": 0,
                "form_points": 0
            }
        
        wins = draws = losses = goals_for = goals_against = 0
        
        for _, match in recent_matches.iterrows():
            is_home = match['home_team'] == team_name
            team_score = match['home_score'] if is_home else match['away_score']
            opponent_score = match['away_score'] if is_home else match['home_score']
            
            goals_for += team_score
            goals_against += opponent_score
            
            if team_score > opponent_score:
                wins += 1
            elif team_score < opponent_score:
                losses += 1
            else:
                draws += 1
        
        matches_played = len(recent_matches)
        points = wins * 3 + draws
        
        return {
            "matches_played": matches_played,
            "wins": wins,
            "draws": draws,
            "losses": losses,
            "goals_for": goals_for,
            "goals_against": goals_against,
            "points": points,
            "avg_goals_for": goals_for / matches_played if matches_played > 0 else 0,
            "avg_goals_against": goals_against / matches_played if matches_played > 0 else 0,
            "win_rate": wins / matches_played if matches_played > 0 else 0,
            "form_points": points / matches_played if matches_played > 0 else 0
        }
    
    def calculate_h2h_stats(self, home_team: str, away_team: str, match_date: datetime, n_matches: int = 10) -> Dict:
        """
        Вычисляет статистику личных встреч между командами
        """
        h2h_matches = self.matches_df[
            (
                ((self.matches_df['home_team'] == home_team) & (self.matches_df['away_team'] == away_team)) |
                ((self.matches_df['home_team'] == away_team) & (self.matches_df['away_team'] == home_team))
            ) & 
            (self.matches_df['match_date'] < match_date)
        ].tail(n_matches)
        
        if len(h2h_matches) == 0:
            return {
                "h2h_matches": 0,
                "home_team_wins": 0,
                "away_team_wins": 0,
                "draws": 0,
                "home_team_win_rate": 0,
                "avg_goals_home": 0,
                "avg_goals_away": 0
            }
        
        home_team_wins = away_team_wins = draws = 0
        total_goals_home = total_goals_away = 0
        
        for _, match in h2h_matches.iterrows():
            if match['home_team'] == home_team:
                # Home team в текущем матче была хозяином
                home_score = match['home_score']
                away_score = match['away_score']
            else:
                # Home team в текущем матче была гостем
                home_score = match['away_score']
                away_score = match['home_score']
            
            total_goals_home += home_score
            total_goals_away += away_score
            
            if home_score > away_score:
                home_team_wins += 1
            elif home_score < away_score:
                away_team_wins += 1
            else:
                draws += 1
        
        matches_played = len(h2h_matches)
        
        return {
            "h2h_matches": matches_played,
            "home_team_wins": home_team_wins,
            "away_team_wins": away_team_wins,
            "draws": draws,
            "home_team_win_rate": home_team_wins / matches_played if matches_played > 0 else 0,
            "avg_goals_home": total_goals_home / matches_played if matches_played > 0 else 0,
            "avg_goals_away": total_goals_away / matches_played if matches_played > 0 else 0
        }
    
    def create_features_for_match(self, home_team: str, away_team: str, match_date: datetime, league: str) -> Dict:
        """
        Создает все признаки для одного матча
        """
        features = {}
        
        # 1. Общая форма команд (последние 5 матчей)
        home_form = self.calculate_team_form(home_team, match_date, n_matches=5)
        away_form = self.calculate_team_form(away_team, match_date, n_matches=5)
        
        # Добавляем признаки с префиксами
        for key, value in home_form.items():
            features[f"home_{key}"] = value
        for key, value in away_form.items():
            features[f"away_{key}"] = value
        
        # 2. Домашняя/выездная форма
        home_home_form = self.calculate_team_form(home_team, match_date, n_matches=5, venue="home")
        away_away_form = self.calculate_team_form(away_team, match_date, n_matches=5, venue="away")
        
        features.update({
            "home_home_win_rate": home_home_form["win_rate"],
            "home_home_avg_goals": home_home_form["avg_goals_for"],
            "away_away_win_rate": away_away_form["win_rate"],
            "away_away_avg_goals": away_away_form["avg_goals_for"]
        })
        
        # 3. Статистика личных встреч
        h2h_stats = self.calculate_h2h_stats(home_team, away_team, match_date)
        for key, value in h2h_stats.items():
            features[f"h2h_{key}"] = value
        
        # 4. Разностные признаки (сила атаки/защиты)
        features.update({
            "attack_strength_diff": home_form["avg_goals_for"] - away_form["avg_goals_against"],
            "defense_strength_diff": away_form["avg_goals_for"] - home_form["avg_goals_against"],
            "form_diff": home_form["form_points"] - away_form["form_points"],
            "win_rate_diff": home_form["win_rate"] - away_form["win_rate"]
        })
        
        # 5. Дополнительные признаки
        features.update({
            "league": league,
            "home_team": home_team,
            "away_team": away_team,
            "match_date": match_date
        })
        
        return features
    
    def create_training_dataset(self) -> pd.DataFrame:
        """
        Создает полный датасет для обучения модели
        """
        if self.matches_df is None:
            print("❌ No data loaded. Call load_data() first.")
            return pd.DataFrame()
        
        print("🏗️ Creating features for all matches...")
        
        feature_rows = []
        
        for idx, match in self.matches_df.iterrows():
            features = self.create_features_for_match(
                home_team=match['home_team'],
                away_team=match['away_team'],
                match_date=match['match_date'],
                league=match['league']
            )
            
            # Добавляем целевую переменную (результат матча)
            features['target'] = match['result']  # 'H', 'D', 'A'
            features['home_score'] = match['home_score']
            features['away_score'] = match['away_score']
            features['match_id'] = match['match_id']
            
            feature_rows.append(features)
            
            # Прогресс
            if idx % 100 == 0:
                print(f"Processed {idx}/{len(self.matches_df)} matches...")
        
        df = pd.DataFrame(feature_rows)
        
        # Удаляем матчи, где не хватает данных для создания признаков
        df = df.dropna()
        
        print(f"✅ Created features for {len(df)} matches")
        return df
    
    def encode_categorical_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Кодирует категориальные признаки для ML модели
        """
        df_encoded = df.copy()
        
        # Кодируем лигу
        league_mapping = {league: idx for idx, league in enumerate(df['league'].unique())}
        df_encoded['league_encoded'] = df_encoded['league'].map(league_mapping)
        
        # Для команд создаем hash-кодирование (для упрощения)
        df_encoded['home_team_hash'] = df_encoded['home_team'].apply(lambda x: hash(x) % 1000)
        df_encoded['away_team_hash'] = df_encoded['away_team'].apply(lambda x: hash(x) % 1000)
        
        # Кодируем целевую переменную
        target_mapping = {'H': 0, 'D': 1, 'A': 2}
        df_encoded['target_encoded'] = df_encoded['target'].map(target_mapping)
        
        return df_encoded
    
    def save_processed_data(self, df: pd.DataFrame, filename: str = "processed_training_data.csv"):
        """
        Сохраняет обработанные данные
        """
        filepath = f"../data/{filename}"
        df.to_csv(filepath, index=False)
        print(f"💾 Processed data saved to {filepath}")

def main():
    """
    Основная функция для создания признаков
    """
    print("🚀 Starting feature engineering...")
    
    fe = FootballFeatureEngineering()
    
    # Загружаем сырые данные
    if not fe.load_data():
        return
    
    # Создаем признаки
    features_df = fe.create_training_dataset()
    
    if not features_df.empty:
        # Кодируем категориальные признаки
        encoded_df = fe.encode_categorical_features(features_df)
        
        # Сохраняем
        fe.save_processed_data(encoded_df)
        
        # Показываем статистику
        print("\n📊 Feature Engineering Summary:")
        print(f"Total training samples: {len(encoded_df)}")
        print(f"Total features: {len(encoded_df.columns)}")
        print("\nTarget distribution:")
        print(encoded_df['target'].value_counts())
        
        # Показываем несколько признаков
        feature_cols = [col for col in encoded_df.columns if not col in ['match_id', 'home_team', 'away_team', 'match_date', 'target', 'home_score', 'away_score']]
        print(f"\nFeature columns ({len(feature_cols)}):")
        for col in feature_cols[:10]:  # показываем первые 10
            print(f"  - {col}")
        if len(feature_cols) > 10:
            print(f"  ... and {len(feature_cols) - 10} more")
    
    print("✅ Feature engineering completed!")

if __name__ == "__main__":
    main()
