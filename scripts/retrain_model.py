"""
Скрипт для переобучения XGBoost модели на основе свежих данных из БД.

Этот скрипт выполняет следующие шаги:
1. Подключается к базе данных.
2. Извлекает все завершенные матчи с результатами.
3. Генерирует признаки (features) для каждого матча на основе предматчевой статистики.
4. Обучает новую модель XGBoost на этих данных.
5. Сохраняет обученную модель в файл, заменяя старую версию.
"""

import os
import sys
import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, log_loss
from datetime import datetime

# Добавляем корневую директорию проекта в sys.path
# Это необходимо, чтобы можно было импортировать модули из проекта (database, models и т.д.)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal
from models import Match, Team

def fetch_training_data():
    """
    Извлекает данные о завершенных матчах из базы данных.
    """
    print("Извлечение данных из БД...")
    db = SessionLocal()
    try:
        # Загружаем все завершенные матчи с результатами
        query = db.query(Match).filter(
            Match.status == 'FINISHED',
            Match.home_score.isnot(None),
            Match.away_score.isnot(None)
        ).all()
        
        if not query:
            print("Не найдено завершенных матчей для обучения.")
            return pd.DataFrame()

        # Преобразуем данные в список словарей
        data = []
        for match in query:
            data.append({
                'match_id': match.id,
                'home_team_id': match.home_team_id,
                'away_team_id': match.away_team_id,
                'home_score': match.home_score,
                'away_score': match.away_score,
                'match_date': match.match_date,
                'league': match.league
            })
        
        print(f"Найдено {len(data)} матчей для обработки.")
        return pd.DataFrame(data)
    finally:
        db.close()

def feature_engineering(df: pd.DataFrame):
    """
    Создает признаки (features) для модели машинного обучения.
    
    В этой демо-версии мы создадим простые признаки.
    В реальной системе здесь был бы сложный расчет формы команд,
    статистики H2H, силы лиги и т.д.
    """
    print("Генерация признаков...")
    if df.empty:
        return df, []

    # Определяем исход матча (целевая переменная)
    # 0 - победа хозяев, 1 - ничья, 2 - победа гостей
    df['outcome'] = np.where(df['home_score'] > df['away_score'], 0,
                             np.where(df['home_score'] == df['away_score'], 1, 2))

    # --- Feature Engineering (упрощенный пример) ---
    # В реальном проекте здесь были бы сложные вычисления:
    # - Форма команды за последние 5-10 игр (процент побед, среднее кол-во голов)
    # - Статистика личных встреч (H2H)
    # - Рейтинг силы команд (например, Elo rating)
    # - Средние показатели команды (голы, удары, угловые и т.д.)
    
    # Для примера, используем ID команд как категориальные признаки
    df['home_team_encoded'] = LabelEncoder().fit_transform(df['home_team_id'])
    df['away_team_encoded'] = LabelEncoder().fit_transform(df['away_team_id'])
    
    # Добавляем день недели как признак
    df['day_of_week'] = df['match_date'].dt.dayofweek

    # Определяем список признаков
    feature_columns = [
        'home_team_encoded',
        'away_team_encoded',
        'day_of_week'
    ]
    
    print(f"Признаки созданы. Используемые колонки: {feature_columns}")
    return df, feature_columns

def train_model(df: pd.DataFrame, feature_columns: list):
    """
    Обучает модель XGBoost и сохраняет ее.
    """
    if df.empty or not feature_columns:
        print("Нет данных для обучения модели.")
        return

    print("Начало обучения модели XGBoost...")
    
    X = df[feature_columns]
    y = df['outcome']

    # Разделяем данные на обучающую и тестовую выборки
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Инициализируем и обучаем модель XGBoost
    model = xgb.XGBClassifier(
        objective='multi:softprob',
        num_class=3,
        eval_metric='mlogloss',
        use_label_encoder=False,
        n_estimators=100,
        learning_rate=0.1,
        max_depth=3,
        subsample=0.8,
        colsample_bytree=0.8
    )

    model.fit(X_train, y_train,
              eval_set=[(X_test, y_test)],
              early_stopping_rounds=10,
              verbose=False)

    # Оцениваем модель
    y_pred_proba = model.predict_proba(X_test)
    accuracy = accuracy_score(y_test, np.argmax(y_pred_proba, axis=1))
    loss = log_loss(y_test, y_pred_proba)

    print(f"Обучение завершено.")
    print(f"Точность на тестовой выборке: {accuracy:.4f}")
    print(f"LogLoss на тестовой выборке: {loss:.4f}")

    # Сохраняем модель
    model_path = os.path.join(os.path.dirname(__file__), '..', 'ml', 'models', 'xgboost_model_retrained.pkl')
    import pickle
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
        
    print(f"Новая модель сохранена в: {model_path}")
    print("Вы можете вручную заменить основной файл модели xgboost_model.pkl на эту версию.")

def main():
    """
    Основная функция для запуска процесса переобучения.
    """
    print(f"--- Запуск переобучения модели: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---")
    
    # 1. Получаем данные
    match_data = fetch_training_data()
    
    # 2. Создаем признаки
    data_with_features, features = feature_engineering(match_data)
    
    # 3. Обучаем модель
    train_model(data_with_features, features)
    
    print(f"--- Переобучение завершено: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---")

if __name__ == "__main__":
    main()
