"""
Champions League Filter Service
Фильтрует матчи только с участием команд Лиги Чемпионов
"""

from typing import List, Dict, Set
from config import settings

class ChampionsLeagueFilter:
    def __init__(self):
        self.champions_league_teams = set(settings.CHAMPIONS_LEAGUE_TEAMS)
        print(f"Champions League teams loaded: {len(self.champions_league_teams)}")
    
    def is_champions_league_team(self, team_name: str) -> bool:
        """
        Проверяет, является ли команда участником Лиги Чемпионов
        """
        # Нормализуем название команды для сравнения
        normalized_name = self._normalize_team_name(team_name)
        
        for cl_team in self.champions_league_teams:
            if self._normalize_team_name(cl_team) == normalized_name:
                return True
        return False
    
    def _normalize_team_name(self, name: str) -> str:
        """
        Нормализует название команды для сравнения
        """
        # Убираем лишние пробелы и приводим к нижнему регистру
        normalized = name.strip().lower()
        
        # Заменяем распространенные вариации названий команд ЛЧ 2024/25
        replacements = {
            # Англия
            'liverpool': 'liverpool',
            'arsenal': 'arsenal',
            'manchester city': 'manchester city',
            'man city': 'manchester city',
            'chelsea': 'chelsea',
            'newcastle': 'newcastle',
            'tottenham': 'tottenham',
            'spurs': 'tottenham',
            
            # Испания
            'barcelona': 'barcelona',
            'barca': 'barcelona',
            'real madrid': 'real madrid',
            'real': 'real madrid',
            'atletico madrid': 'atletico madrid',
            'atletico': 'atletico madrid',
            'athletic bilbao': 'athletic bilbao',
            'athletic': 'athletic bilbao',
            'villarreal': 'villarreal',
            
            # Италия
            'napoli': 'napoli',
            'inter milan': 'inter milan',
            'inter': 'inter milan',
            'atalanta': 'atalanta',
            'juventus': 'juventus',
            'juve': 'juventus',
            
            # Германия
            'bayern munich': 'bayern munich',
            'bayern': 'bayern munich',
            'bayer leverkusen': 'bayer leverkusen',
            'leverkusen': 'bayer leverkusen',
            'eintracht frankfurt': 'eintracht frankfurt',
            'eintracht': 'eintracht frankfurt',
            'borussia dortmund': 'borussia dortmund',
            'dortmund': 'borussia dortmund',
            
            # Франция
            'paris saint-germain': 'paris saint-germain',
            'psg': 'paris saint-germain',
            'olympique marseille': 'olympique marseille',
            'marseille': 'olympique marseille',
            'monaco': 'monaco',
            
            # Нидерланды
            'psv eindhoven': 'psv eindhoven',
            'psv': 'psv eindhoven',
            'ajax': 'ajax',
            
            # Португалия
            'sporting cp': 'sporting cp',
            'sporting': 'sporting cp',
            'benfica': 'benfica',
            
            # Бельгия
            'union saint-gilloise': 'union saint-gilloise',
            'union': 'union saint-gilloise',
            'club brugge': 'club brugge',
            'brugge': 'club brugge',
            
            # Другие страны
            'galatasaray': 'galatasaray',
            'slavia prague': 'slavia prague',
            'olympiacos': 'olympiacos',
            'bodo/glimt': 'bodo/glimt',
            'copenhagen': 'copenhagen',
            'kairat': 'kairat',
            'pafos': 'pafos',
            'qarabag': 'qarabag'
        }
        
        return replacements.get(normalized, normalized)
    
    def filter_champions_league_matches(self, matches: List[Dict]) -> List[Dict]:
        """
        Фильтрует матчи, оставляя только с участием команд ЛЧ
        """
        filtered_matches = []
        
        for match in matches:
            home_team = match.get('home_team', '')
            away_team = match.get('away_team', '')
            
            # Проверяем, участвует ли хотя бы одна команда в ЛЧ
            if (self.is_champions_league_team(home_team) or 
                self.is_champions_league_team(away_team)):
                
                # Добавляем метку о том, что это матч с командой ЛЧ
                match['champions_league_match'] = True
                match['cl_teams'] = []
                
                if self.is_champions_league_team(home_team):
                    match['cl_teams'].append(home_team)
                if self.is_champions_league_team(away_team):
                    match['cl_teams'].append(away_team)
                
                filtered_matches.append(match)
        
        print(f"Filtered {len(filtered_matches)} Champions League matches from {len(matches)} total")
        return filtered_matches
    
    def get_team_priority(self, team_name: str) -> int:
        """
        Возвращает приоритет команды (1 = высший, 3 = низший)
        """
        if not self.is_champions_league_team(team_name):
            return 3  # Низкий приоритет для команд не из ЛЧ
        
        # Топ-команды (исторически сильные)
        top_teams = {
            'real madrid', 'barcelona', 'bayern munich', 'manchester city',
            'paris saint-germain', 'liverpool', 'chelsea', 'arsenal',
            'juventus', 'inter milan', 'atletico madrid', 'napoli'
        }
        
        # Средние команды
        mid_teams = {
            'tottenham', 'newcastle', 'athletic bilbao', 'villarreal',
            'atalanta', 'bayer leverkusen', 'eintracht frankfurt', 'borussia dortmund',
            'olympique marseille', 'monaco', 'psv eindhoven', 'ajax',
            'sporting cp', 'benfica', 'union saint-gilloise', 'club brugge'
        }
        
        normalized_name = self._normalize_team_name(team_name)
        
        if normalized_name in top_teams:
            return 1  # Высший приоритет
        elif normalized_name in mid_teams:
            return 2  # Средний приоритет
        else:
            return 2  # Средний приоритет для остальных команд ЛЧ
    
    def get_champions_league_teams_by_league(self) -> Dict[str, List[str]]:
        """
        Возвращает команды ЛЧ по лигам
        """
        teams_by_league = {
            "Premier League": [],
            "La Liga": [],
            "Serie A": [],
            "Bundesliga": [],
            "Ligue 1": [],
            "Other": []
        }
        
        for team in self.champions_league_teams:
            if team in ["Liverpool", "Arsenal", "Manchester City", "Chelsea", "Newcastle", "Tottenham"]:
                teams_by_league["Premier League"].append(team)
            elif team in ["Barcelona", "Real Madrid", "Atletico Madrid", "Athletic Bilbao", "Villarreal"]:
                teams_by_league["La Liga"].append(team)
            elif team in ["Napoli", "Inter Milan", "Atalanta", "Juventus"]:
                teams_by_league["Serie A"].append(team)
            elif team in ["Bayern Munich", "Bayer Leverkusen", "Eintracht Frankfurt", "Borussia Dortmund"]:
                teams_by_league["Bundesliga"].append(team)
            elif team in ["Paris Saint-Germain", "Olympique Marseille", "Monaco"]:
                teams_by_league["Ligue 1"].append(team)
            else:
                teams_by_league["Other"].append(team)
        
        return teams_by_league
