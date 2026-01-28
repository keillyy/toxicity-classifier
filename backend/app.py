from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import sys
import os

# Добавляем путь для импорта модели
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model import check_toxic

app = FastAPI(
    title="Toxicity Checker API",
    description="API для проверки текста на токсичность",
    version="1.0.0"
)

# Разрешаем CORS для локальной разработки
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В продакшене нужно указать конкретные домены
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TextRequest(BaseModel):
    text: str

class ToxicityResponse(BaseModel):
    is_toxic: bool
    score: float
    message: str

@app.get("/")
async def root():
    """Корневой endpoint для проверки работы API"""
    return {"message": "Toxicity Checker API работает!", "status": "OK"}

@app.post("/predict", response_model=ToxicityResponse)
async def predict_toxicity(request: TextRequest):
    """
    Проверяет текст на токсичность
    
    - **text**: текст для проверки
    """
    if not request.text or not request.text.strip():
        return ToxicityResponse(
            is_toxic=False,
            score=0.0,
            message="Получен пустой текст"
        )
    
    try:
        result = check_toxic(request.text)
        
        # Адаптируем результат под разные форматы (как в вашем боте)
        if isinstance(result, dict):
            is_toxic = result.get('is_toxic', False)
            score = result.get('score', 0.0)
        else:
            is_toxic = bool(result)
            score = 1.0 if is_toxic else 0.0
        
        # Формируем человеко-читаемое сообщение
        if is_toxic:
            message = f"Токсичное сообщение"
        else:
            message = f"Нетоксичное сообщение"
        
        return ToxicityResponse(
            is_toxic=is_toxic,
            score=float(score),
            message=message
        )
        
    except Exception as e:
        return ToxicityResponse(
            is_toxic=False,
            score=0.0,
            message=f"Ошибка при обработке: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    print("🌐 Запуск FastAPI сервера...")
    print("📚 Документация API доступна по адресу: http://127.0.0.1:8000/docs")
    uvicorn.run(
        "app:app",
        host="127.0.0.1",
        port=8081,
        reload=True  # Автоматическая перезагрузка при изменениях
    )