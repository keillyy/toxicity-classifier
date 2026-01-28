import streamlit as st
import requests
import time
from datetime import datetime

# Конфигурация страницы
st.set_page_config(
    page_title="Проверка токсичности текста",
    page_icon="🔍",
    layout="centered"
)

# Стили CSS для улучшения внешнего вида
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 2rem;
    }
    .toxic {
        color: #D32F2F;
        font-weight: bold;
        font-size: 1.5rem;
    }
    .non-toxic {
        color: #388E3C;
        font-weight: bold;
        font-size: 1.5rem;
    }
    .stButton > button {
        width: 100%;
        background-color: #1E88E5;
        color: white;
        font-weight: bold;
        padding: 0.75rem;
        border-radius: 0.5rem;
        border: none;
    }
    .stButton > button:hover {
        background-color: #1565C0;
    }
    .result-box {
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        background-color: #F5F5F5;
    }
</style>
""", unsafe_allow_html=True)

# Заголовок приложения
st.markdown('<h1 class="main-header">🔍 Проверка текста на токсичность</h1>', unsafe_allow_html=True)

# Описание
st.markdown("""
Это приложение проверяет текст на наличие токсичного контента.
Введите текст в поле ниже и нажмите кнопку "Проверить".
""")

# URL бэкенда (по умолчанию локальный)
BACKEND_URL = "http://127.0.0.1:8081"

# Боковая панель для настроек
with st.sidebar:
    st.header("⚙️ Настройки")
    backend_url = st.text_input("URL бэкенда", BACKEND_URL)
    st.markdown("---")
    st.markdown("### Информация")
    st.markdown("""
    **Как это работает:**
    1. Введите текст в поле
    2. Нажмите "Проверить"
    3. Система отправит текст на анализ
    4. Получите результат
    """)

# Основная область приложения
col1, col2 = st.columns([3, 1])

with col1:
    # Поле для ввода текста
    user_text = st.text_area(
        "Введите текст для проверки:",
        height=150,
        placeholder="Напишите здесь текст для проверки на токсичность...",
        help="Максимальная длина текста - 1000 символов"
    )
    
    # Ограничение длины
    if user_text and len(user_text) > 1000:
        st.warning("⚠️ Текст превышает 1000 символов. Будут проверены только первые 1000 символов.")
        user_text = user_text[:1000]

# Кнопка проверки
check_button = st.button("🔍 Проверить текст", type="primary")

# Область для результата
result_placeholder = st.empty()

if check_button:
    if not user_text or not user_text.strip():
        st.error("⚠️ Пожалуйста, введите текст для проверки!")
    else:
        try:
            # Показываем индикатор загрузки
            with st.spinner("🔬 Анализируем текст..."):
                # Имитация задержки для лучшего UX (можно убрать)
                time.sleep(0.5)
                
                # Отправляем запрос на бэкенд
                response = requests.post(
                    f"{backend_url}/predict",
                    json={"text": user_text},
                    timeout=10
                )
            
            if response.status_code == 200:
                result = response.json()
                
                # Отображаем результат
                result_placeholder.markdown('<div class="result-box">', unsafe_allow_html=True)
                
                # Иконка и заголовок результата
                if result["is_toxic"]:
                    st.markdown(f'<p class="toxic">🚫 ТОКСИЧНЫЙ ТЕКСТ</p>', unsafe_allow_html=True)
                    st.error(result["message"])
                else:
                    st.markdown(f'<p class="non-toxic">✅ НЕТОКСИЧНЫЙ ТЕКСТ</p>', unsafe_allow_html=True)
                    st.success(result["message"])
                
                result_placeholder.markdown('</div>', unsafe_allow_html=True)
                
            else:
                st.error(f"Ошибка при обращении к серверу (код: {response.status_code})")
                
        except requests.exceptions.ConnectionError:
            st.error("Не удалось подключиться к серверу.")
        except Exception as e:
            st.error(f"Произошла ошибка: {str(e)}")