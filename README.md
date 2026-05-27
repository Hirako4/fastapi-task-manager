# 🍍 Task Manager API

FastAPI приложение для управления задачами с интеграционными тестами, Docker и WebSocket.

## 🚀 Быстрый старт

### Локальный запуск

```bash
# 1. Создай виртуальное окружение
python -m venv .venv

# 2. Активируй его
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# 3. Установи зависимости
pip install -r requirements.txt

# 4. Запусти приложение
uvicorn app.main:app --reload

# 5. Открой в браузере: http://localhost:8000/docs