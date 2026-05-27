import sys
import os

# 🔑 Жёстко добавляем корень проекта в sys.path ДО загрузки pytest
PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import pytest

# Запускаем pytest программно с нужными параметрами
exit_code = pytest.main([
    "tests/",
    "-v",
    "-o", "asyncio_mode=auto",
    "--tb=short"
])

sys.exit(exit_code)