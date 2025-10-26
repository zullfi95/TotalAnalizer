"""
Маппинг стадионов к городам для получения погоды
"""

# Маппинг известных стадионов к городам
VENUE_TO_CITY = {
    # Англия - Premier League
    "Old Trafford": "Manchester",
    "Etihad Stadium": "Manchester",
    "Anfield": "Liverpool",
    "Emirates Stadium": "London",
    "Stamford Bridge": "London",
    "Tottenham Hotspur Stadium": "London",
    "London Stadium": "London",
    "Villa Park": "Birmingham",
    "St James' Park": "Newcastle",
    "Goodison Park": "Liverpool",
    
    # Испания - La Liga
    "Santiago Bernabéu": "Madrid",
    "Camp Nou": "Barcelona",
    "Spotify Camp Nou": "Barcelona",
    "Wanda Metropolitano": "Madrid",
    "Mestalla": "Valencia",
    "Ramón Sánchez Pizjuán": "Sevilla",
    "San Mamés": "Bilbao",
    "Benito Villamarín": "Sevilla",
    
    # Италия - Serie A
    "San Siro": "Milan",
    "Stadio Olimpico": "Rome",
    "Allianz Stadium": "Turin",
    "Diego Armando Maradona": "Naples",
    "Artemio Franchi": "Florence",
    
    # Германия - Bundesliga
    "Allianz Arena": "Munich",
    "Signal Iduna Park": "Dortmund",
    "Red Bull Arena": "Leipzig",
    "Mercedes-Benz Arena": "Stuttgart",
    "Olympiastadion": "Berlin",
    
    # Франция - Ligue 1
    "Parc des Princes": "Paris",
    "Stade Vélodrome": "Marseille",
    "Groupama Stadium": "Lyon",
    "Stade Pierre-Mauroy": "Lille",
    
    # Лига Чемпионов - дополнительные стадионы
    "Estádio da Luz": "Lisbon",
    "Estádio do Dragão": "Porto",
    "Johan Cruyff Arena": "Amsterdam",
    "De Kuip": "Rotterdam",
}

# Маппинг команд к городам (fallback)
TEAM_TO_CITY = {
    # Англия
    "Manchester United": "Manchester",
    "Manchester City": "Manchester",
    "Liverpool": "Liverpool",
    "Arsenal": "London",
    "Chelsea": "London",
    "Tottenham": "London",
    "West Ham": "London",
    "Aston Villa": "Birmingham",
    "Newcastle": "Newcastle",
    "Everton": "Liverpool",
    
    # Испания
    "Real Madrid": "Madrid",
    "Barcelona": "Barcelona",
    "Atletico Madrid": "Madrid",
    "Valencia": "Valencia",
    "Sevilla": "Sevilla",
    "Athletic Bilbao": "Bilbao",
    "Real Betis": "Sevilla",
    
    # Италия
    "AC Milan": "Milan",
    "Inter": "Milan",
    "Juventus": "Turin",
    "Roma": "Rome",
    "Lazio": "Rome",
    "Napoli": "Naples",
    "Fiorentina": "Florence",
    
    # Германия
    "Bayern Munich": "Munich",
    "Borussia Dortmund": "Dortmund",
    "RB Leipzig": "Leipzig",
    "VfB Stuttgart": "Stuttgart",
    "Hertha Berlin": "Berlin",
    
    # Франция
    "PSG": "Paris",
    "Paris Saint-Germain": "Paris",
    "Marseille": "Marseille",
    "Lyon": "Lyon",
    "Lille": "Lille",
}

def get_city_from_venue(venue: str) -> str:
    """
    Получить город по названию стадиона
    """
    if not venue or venue == "Unknown":
        return None
    
    # Прямой поиск в маппинге
    if venue in VENUE_TO_CITY:
        return VENUE_TO_CITY[venue]
    
    # Поиск по частичному совпадению
    venue_lower = venue.lower()
    for stadium, city in VENUE_TO_CITY.items():
        if stadium.lower() in venue_lower or venue_lower in stadium.lower():
            return city
    
    return None

def get_city_from_team(team_name: str) -> str:
    """
    Получить город по названию команды (fallback)
    """
    if not team_name:
        return None
    
    # Прямой поиск
    if team_name in TEAM_TO_CITY:
        return TEAM_TO_CITY[team_name]
    
    # Поиск по частичному совпадению
    team_lower = team_name.lower()
    for team, city in TEAM_TO_CITY.items():
        if team.lower() in team_lower or team_lower in team.lower():
            return city
    
    return None

def get_match_city(venue: str = None, home_team: str = None, away_team: str = None) -> str:
    """
    Определить город матча
    Приоритет: venue -> home_team -> away_team
    """
    # Сначала пробуем по стадиону
    if venue:
        city = get_city_from_venue(venue)
        if city:
            return city
    
    # Затем по домашней команде
    if home_team:
        city = get_city_from_team(home_team)
        if city:
            return city
    
    # В крайнем случае по гостевой команде
    if away_team:
        city = get_city_from_team(away_team)
        if city:
            return city
    
    return None

