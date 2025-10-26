"""
Football Data Collector
Собирает исторические данные матчей для обучения ML модели
"""

import requests
import pandas as pd
import time
from datetime import datetime, timedelta
import os
from typing import Dict, List, Optional

class FootballDataCollector:
    def __init__(self):
        self.football_data_api_key = os.getenv("FOOTBALL_DATA_API_KEY")
        self.base_url = "https://api.football-data.org/v4"
        self.headers = {
            "X-Auth-Token": self.football_data_api_key
        } if self.football_data_api_key else {}
        
        # Major league IDs (Football-Data.org format)
        self.leagues = {
            "PL": {"name": "Premier League", "id": "PL"},
            "BL1": {"name": "Bundesliga", "id": "BL1"}, 
            "SA": {"name": "Serie A", "id": "SA"},
            "PD": {"name": "La Liga", "id": "PD"},
            "FL1": {"name": "Ligue 1", "id": "FL1"}
        }
    
    def get_matches_for_season(self, league_code: str, season: str) -> List[Dict]:
        """
        Получает все матчи для конкретной лиги и сезона
        """
        url = f"{self.base_url}/competitions/{league_code}/matches"
        params = {
            "season": season,
            "status": "FINISHED"  # Только завершенные матчи
        }
        
        try:
            response = requests.get(url, headers=self.headers, params=params)
            if response.status_code == 200:
                data = response.json()
                matches = data.get("matches", [])
                print(f"✅ {league_code} {season}: {len(matches)} matches")
                return matches
            elif response.status_code == 429:
                print("⏳ Rate limit hit, waiting...")
                time.sleep(60)  # Wait 1 minute for rate limit
                return self.get_matches_for_season(league_code, season)
            else:
                print(f"❌ Error {response.status_code} for {league_code} {season}")
                return []
        except Exception as e:
            print(f"❌ Exception getting {league_code} {season}: {e}")
            return []
    
    def get_team_form(self, team_id: str, match_date: str, n_matches: int = 5) -> Dict:
        """
        Получает форму команды (последние N матчей до указанной даты)
        Это заглушка - в реальности нужно будет реализовать через API или базу данных
        """
        # Placeholder - в реальной реализации здесь будет логика получения формы
        return {
            "wins": 0,
            "draws": 0,
            "losses": 0,
            "goals_for": 0,
            "goals_against": 0,
            "points": 0
        }
    
    def collect_historical_data(self, seasons: List[str] = None) -> pd.DataFrame:
        """
        Основная функция для сбора исторических данных
        """
        if seasons is None:
            # По умолчанию собираем последние 3 сезона
            current_year = datetime.now().year
            seasons = [str(year) for year in range(current_year - 3, current_year)]
        
        all_matches = []
        
        for league_code, league_info in self.leagues.items():
            print(f"\n🏆 Collecting data for {league_info['name']}...")
            
            for season in seasons:
                matches = self.get_matches_for_season(league_code, season)
                
                for match in matches:
                    # Извлекаем базовую информацию о матче
                    match_data = {
                        "match_id": match["id"],
                        "league": league_code,
                        "season": season,
                        "match_date": match["utcDate"],
                        "home_team": match["homeTeam"]["name"],
                        "away_team": match["awayTeam"]["name"],
                        "home_score": match["score"]["fullTime"]["home"],
                        "away_score": match["score"]["fullTime"]["away"],
                        "home_team_id": match["homeTeam"]["id"],
                        "away_team_id": match["awayTeam"]["id"]
                    }
                    
                    # Определяем результат
                    if match_data["home_score"] > match_data["away_score"]:
                        match_data["result"] = "H"  # Home win
                    elif match_data["home_score"] < match_data["away_score"]:
                        match_data["result"] = "A"  # Away win
                    else:
                        match_data["result"] = "D"  # Draw
                    
                    all_matches.append(match_data)
                
                # Пауза между запросами для соблюдения rate limit
                time.sleep(1)
        
        df = pd.DataFrame(all_matches)
        print(f"\n✅ Total matches collected: {len(df)}")
        return df
    
    def save_data(self, df: pd.DataFrame, filename: str = "historical_matches.csv"):
        """
        Сохраняет данные в CSV файл
        """
        filepath = f"../data/{filename}"
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        df.to_csv(filepath, index=False)
        print(f"💾 Data saved to {filepath}")

def main():
    """
    Основная функция для запуска сборщика данных
    """
    collector = FootballDataCollector()
    
    print("🚀 Starting football data collection...")
    print("📊 This will collect historical match data for ML training")
    
    # Собираем данные за последние 3 сезона
    df = collector.collect_historical_data()
    
    if not df.empty:
        # Сохраняем сырые данные
        collector.save_data(df, "raw_historical_matches.csv")
        
        # Показываем базовую статистику
        print("\n📈 Data Summary:")
        print(f"Total matches: {len(df)}")
        print(f"Leagues: {df['league'].unique()}")
        print(f"Seasons: {df['season'].unique()}")
        print(f"Date range: {df['match_date'].min()} to {df['match_date'].max()}")
        print("\nResult distribution:")
        print(df["result"].value_counts())
    else:
        print("❌ No data collected. Check your API key and connection.")

if __name__ == "__main__":
    main()
