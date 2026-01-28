import joblib
import re
import nltk
from nltk.corpus import stopwords
from pymorphy3 import MorphAnalyzer
import os

# Инициализация при импорте
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

morph = MorphAnalyzer()
russian_stopwords = set(stopwords.words('russian'))

def clean_text(text):
    """Очистка текста"""
    if not isinstance(text, str):
        return ""

    text = str(text).lower()
    text = re.sub(r'https?://\S+|www\.\S+', ' URL ', text)  # URL
    text = re.sub(r'\S+@\S+', ' EMAIL ', text)  # Email
    text = re.sub(r'[\+\(]?[0-9][0-9\-\(\)\.]{8,}[0-9]', ' PHONE ', text)  # Телефоны
    text = re.sub(r'@\w+', ' USER ', text)  # Упоминания
    text = re.sub(r'#\w+', ' HASHTAG ', text)  # Хэштеги
    text = text.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')
    text = re.sub(r'<.*?>', ' ', text)  # HTML теги
    text = re.sub(r'[^а-яёa-z\s]', ' ', text)  # Лишние символы
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def normalize_text(text, remove_stopwords=True):
    """Нормализация текста"""

    if not text:
        return ""

    tokens = text.split()
    processed_tokens = []

    for token in tokens:
        if token in ['URL', 'EMAIL', 'PHONE', 'USER', 'HASHTAG']:
            processed_tokens.append(token)
            continue

        parsed = morph.parse(token)[0]
        lemma = parsed.normal_form

        if remove_stopwords:
            if lemma in russian_stopwords and lemma not in ['не', 'ни', 'нет']:
                continue

        processed_tokens.append(lemma)

    return processed_tokens

def preprocess_text(text):
    """Полная обработка текста"""
    cleaned = clean_text(text)
    normalized = normalize_text(cleaned, remove_stopwords=True)
    return normalized


class ToxicityModel:
    """
    Класс для работы с моделью проверки токсичности.
    Включает ВСЕ функции: предобработку, векторизацию и предсказание.
    """
    
    def __init__(self, model_path='models\\complement_nb_model.joblib', 
                 vectorizer_path='models\\tfidf_vectorizer.pkl'):
        """
        Инициализация модели.
        
        Args:
            model_path: путь к файлу модели XGBoost (.model)
            vectorizer_path: путь к файлу TF-IDF векторизатора (.pkl)
        """

        base_dir = os.path.dirname(os.path.abspath(__file__))

        self.model_path = base_dir + '\\' + model_path
        print(self.model_path)
        self.vectorizer_path = base_dir + '\\' + vectorizer_path
        self.model = None
        self.vectorizer = None
        self.is_loaded = False
        
    def load(self):
        """Загрузка модели и векторизатора из файлов"""
        try:
            print("🔄 Загружаем модель...")
            
            # Загружаем модель из файла .model
            # import xgboost as xgb
            # self.model = xgb.XGBClassifier()

            components = joblib.load(self.model_path)
            self.model = components['model']
            
            self.vectorizer = joblib.load(self.vectorizer_path)
            print(f"✅ TF-IDF векторизатор загружен из {self.vectorizer_path}")
            
            self.is_loaded = True
            return True
            
        except FileNotFoundError as e:
            print(f"❌ Файл не найден: {e}")
            print("Убедитесь, что файлы модели лежат в папке models/")
            print(f"Ожидаемые файлы: {self.model_path}, {self.vectorizer_path}")
            return False
        except Exception as e:
            print(f"❌ Ошибка загрузки: {e}")
            return False
    
    def check_toxic(self, text):
        """
        Основная функция для проверки токсичности текста.
        
        Args:
            text: строка с текстом для проверки
            
        Returns:
            dict: {
                'is_toxic': bool,
                'prediction': int (0 или 1),
                'toxicity_score': float (вероятность),
                'text_preview': str
            }
        """
        if not self.is_loaded:
            raise ValueError("Модель не загружена. Вызовите model.load() сначала.")
        
        # 1. Предобработка текста
        processed_tokens = preprocess_text(text)
        
        # 2. Преобразуем токены обратно в строку для векторизации
        processed_text_str = ' '.join(processed_tokens)
        
        # 3. Векторизация
        tfidf_vectors = self.vectorizer.transform([processed_text_str])
        
        # 4. Предсказание
        prediction = self.model.predict(tfidf_vectors)[0]
        probabilities = self.model.predict_proba(tfidf_vectors)[0]

        # 5. Определяем токсичность
        # Берем вероятность класса 1 (токсичный)
        toxicity_score = float(probabilities[1])
        is_toxic = bool(prediction == 1)

        print(probabilities)

        
        return {
            'is_toxic': is_toxic,
            'prediction': int(prediction),
            'toxicity_score': toxicity_score,
            'text_preview': text[:100] + "..." if len(text) > 100 else text
        }
    
    def check_toxic_simple(self, text):
        """
        Упрощенная версия, возвращает только True/False.
        """
        result = self.check_toxic(text)
        return result['is_toxic']
    
    def check_batch(self, texts):
        """
        Проверка нескольких текстов.
        
        Args:
            texts: список строк
            
        Returns:
            list: список результатов для каждого текста
        """
        results = []
        for text in texts:
            result = self.check_toxic(text)
            results.append(result)
        return results

# Создаем глобальный экземпляр для удобства
toxicity_model = ToxicityModel()

# Алиас для вашей оригинальной функции
def check_toxic(text):
    """
    Функция-обертка для совместимости с вашим кодом.
    Использует глобальный экземпляр toxicity_model.
    """
    if not toxicity_model.is_loaded:
        toxicity_model.load()
    return toxicity_model.check_toxic_simple(text)

# Дополнительная функция для получения полной информации
def check_toxic_detailed(text):
    """
    Возвращает подробную информацию о проверке.
    """
    if not toxicity_model.is_loaded:
        toxicity_model.load()
    return toxicity_model.check_toxic(text)