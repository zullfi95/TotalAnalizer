"""
XGBoost Model Training for Football Match Prediction
Обучает модель на подготовленных данных и оценивает ее качество
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import xgboost as xgb
import pickle
import os
from datetime import datetime
import json

class FootballModelTrainer:
    def __init__(self):
        self.model = None
        self.feature_columns = None
        self.model_metadata = {}
        
    def load_data(self, filepath: str = "../data/processed_training_data.csv"):
        """
        Загружает подготовленные данные для обучения
        """
        try:
            df = pd.read_csv(filepath)
            print(f"✅ Loaded {len(df)} training samples")
            return df
        except FileNotFoundError:
            print(f"❌ File {filepath} not found. Run feature_engineering.py first.")
            return None
    
    def prepare_features(self, df: pd.DataFrame):
        """
        Подготавливает признаки и целевую переменную для обучения
        """
        # Исключаем служебные колонки
        exclude_columns = [
            'match_id', 'home_team', 'away_team', 'match_date', 
            'target', 'target_encoded', 'home_score', 'away_score', 'league'
        ]
        
        # Выбираем только числовые признаки для модели
        feature_columns = [col for col in df.columns if col not in exclude_columns]
        
        # Убираем колонки с NaN значениями
        feature_columns = [col for col in feature_columns if df[col].notna().all()]
        
        self.feature_columns = feature_columns
        
        X = df[feature_columns]
        y = df['target_encoded']  # 0=Home win, 1=Draw, 2=Away win
        
        print(f"📊 Features selected: {len(feature_columns)}")
        print(f"Features: {feature_columns[:10]}{'...' if len(feature_columns) > 10 else ''}")
        
        return X, y
    
    def train_model(self, X, y, test_size=0.2, random_state=42):
        """
        Обучает XGBoost модель
        """
        # Разделяем данные
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        print(f"📚 Training set: {len(X_train)} samples")
        print(f"🧪 Test set: {len(X_test)} samples")
        
        # Настройки XGBoost для многоклассовой классификации
        self.model = xgb.XGBClassifier(
            objective='multi:softprob',  # Для получения вероятностей
            num_class=3,  # 3 класса: Home win, Draw, Away win
            n_estimators=200,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=random_state,
            eval_metric='mlogloss'
        )
        
        # Обучаем модель
        print("🏋️ Training XGBoost model...")
        self.model.fit(
            X_train, y_train,
            eval_set=[(X_test, y_test)],
            verbose=False
        )
        
        # Предсказания
        y_pred = self.model.predict(X_test)
        y_pred_proba = self.model.predict_proba(X_test)
        
        # Оценка качества
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\n📈 Model Performance:")
        print(f"Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
        
        # Подробный отчет
        target_names = ['Home Win', 'Draw', 'Away Win']
        print("\n📊 Classification Report:")
        print(classification_report(y_test, y_pred, target_names=target_names))
        
        # Матрица ошибок
        print("\n🎯 Confusion Matrix:")
        cm = confusion_matrix(y_test, y_pred)
        print("     ", " ".join(f"{name:>8}" for name in target_names))
        for i, (true_label, row) in enumerate(zip(target_names, cm)):
            print(f"{true_label:>8} {' '.join(f'{val:>8}' for val in row)}")
        
        # Кросс-валидация
        print("\n🔄 Cross-validation (5-fold):")
        cv_scores = cross_val_score(self.model, X, y, cv=5, scoring='accuracy')
        print(f"CV Accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        
        # Важность признаков
        print("\n🔍 Top 10 Most Important Features:")
        feature_importance = self.model.feature_importances_
        importance_df = pd.DataFrame({
            'feature': self.feature_columns,
            'importance': feature_importance
        }).sort_values('importance', ascending=False)
        
        for i, (_, row) in enumerate(importance_df.head(10).iterrows()):
            print(f"{i+1:2d}. {row['feature']:25} {row['importance']:.4f}")
        
        # Сохраняем метаданные
        self.model_metadata = {
            'training_date': datetime.now().isoformat(),
            'total_samples': len(X),
            'training_samples': len(X_train),
            'test_samples': len(X_test),
            'test_accuracy': float(accuracy),
            'cv_accuracy_mean': float(cv_scores.mean()),
            'cv_accuracy_std': float(cv_scores.std()),
            'feature_count': len(self.feature_columns),
            'feature_columns': self.feature_columns,
            'top_features': importance_df.head(10).to_dict('records')
        }
        
        return X_test, y_test, y_pred, y_pred_proba
    
    def save_model(self, model_path: str = "models/xgboost_model.pkl", metadata_path: str = "models/model_metadata.json"):
        """
        Сохраняет обученную модель и метаданные
        """
        # Создаем папку если не существует
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        
        # Сохраняем модель
        with open(model_path, 'wb') as f:
            pickle.dump({
                'model': self.model,
                'feature_columns': self.feature_columns
            }, f)
        
        # Сохраняем метаданные
        with open(metadata_path, 'w') as f:
            json.dump(self.model_metadata, f, indent=2)
        
        print(f"💾 Model saved to {model_path}")
        print(f"📋 Metadata saved to {metadata_path}")
    
    def predict_match(self, features: dict) -> dict:
        """
        Предсказывает результат матча по признакам
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train_model() first.")
        
        # Преобразуем признаки в DataFrame
        feature_df = pd.DataFrame([features])
        
        # Выбираем только нужные колонки в правильном порядке
        X = feature_df[self.feature_columns]
        
        # Получаем вероятности
        probabilities = self.model.predict_proba(X)[0]
        
        return {
            'home_win_prob': float(probabilities[0]),
            'draw_prob': float(probabilities[1]),
            'away_win_prob': float(probabilities[2]),
            'predicted_outcome': ['Home Win', 'Draw', 'Away Win'][np.argmax(probabilities)],
            'confidence': float(np.max(probabilities))
        }

def main():
    """
    Основная функция для обучения модели
    """
    print("🚀 Starting XGBoost model training...")
    
    trainer = FootballModelTrainer()
    
    # Загружаем данные
    df = trainer.load_data()
    if df is None:
        return
    
    # Подготавливаем признаки
    X, y = trainer.prepare_features(df)
    
    # Обучаем модель
    X_test, y_test, y_pred, y_pred_proba = trainer.train_model(X, y)
    
    # Сохраняем модель
    trainer.save_model()
    
    # Пример предсказания (с заглушечными данными)
    print("\n🔮 Example prediction:")
    try:
        example_features = {col: 0.5 for col in trainer.feature_columns}  # Заглушка
        prediction = trainer.predict_match(example_features)
        print(f"Home Win: {prediction['home_win_prob']:.3f}")
        print(f"Draw: {prediction['draw_prob']:.3f}")
        print(f"Away Win: {prediction['away_win_prob']:.3f}")
        print(f"Prediction: {prediction['predicted_outcome']} (confidence: {prediction['confidence']:.3f})")
    except Exception as e:
        print(f"⚠️ Example prediction failed: {e}")
    
    print("\n✅ Model training completed!")
    print("🎯 Next steps:")
    print("   1. Check model accuracy (aim for >55%)")
    print("   2. If accuracy is low, collect more data or tune hyperparameters")
    print("   3. Proceed to Phase 2: Backend API Implementation")

if __name__ == "__main__":
    main()
