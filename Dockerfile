# Multi-stage build
# Stage 1: Builder - компилируем Cython пакеты
FROM python:3.12-slim AS builder
WORKDIR /src

# Устанавливаем build-зависимости
RUN apt-get update \
 && apt-get install -y --no-install-recommends build-essential gcc python3-dev ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# Копируем requirements
COPY requirements/ requirements/
COPY deploy/offline-dependencies/ deploy/offline-dependencies/

# Устанавливаем pip, setuptools<81 (для pkg_resources), wheel и Cython
RUN pip install --upgrade pip && pip install "setuptools<81" wheel Cython

# Копируем исходники compiled_app для сборки
COPY deploy/docker/compiled_app ./deploy/docker/compiled_app

# Удаляем только старые бинарные .so, чтобы пересобрать под Python 3.12
# C-файлы (сгенерированы Cython) оставляем для сборки.
RUN if [ -d deploy/docker/compiled_app/src ]; then \
      find deploy/docker/compiled_app/src -type f \( -name "*.so" -o -name "*.cpython-*" \) -delete || true; \
    fi

# Пересобираем .so файлы из .c файлов для Python 3.12
RUN if [ -d deploy/docker/compiled_app ]; then \
      echo "=== Recompiling .so files from .c files for Python 3.12 ===" && \
      cd deploy/docker/compiled_app && \
      python3 rebuild_so.py || echo "Warning: Some .so files may not have been recompiled"; \
    fi

# Собираем wheel пакет с Cython модулями
# --no-build-isolation использует уже установленный Cython из окружения
RUN cd deploy/docker/compiled_app && \
    echo "=== Checking src/ structure ===" && \
    ls -la src/ && \
    echo "=== Checking if apps exists ===" && \
    ls -la src/apps/ || echo "apps directory missing!" && \
    echo "=== Building wheel ===" && \
    pip wheel --no-deps --no-build-isolation --wheel-dir=/wheels .

# Проверяем содержимое wheel
RUN echo "=== Wheel contents ===" && \
    python -m zipfile -l /wheels/*.whl | grep -E "apps|config|core" || echo "WARNING: No apps/config/core in wheel!"

# Stage 2: Runtime - финальный образ
FROM python:3.12-slim
WORKDIR /app

# Устанавливаем runtime зависимости
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# Копируем requirements и устанавливаем зависимости
COPY requirements/ requirements/
RUN pip install --upgrade pip && pip install wheel
RUN pip install --no-cache-dir -r requirements/base.txt

# Фиксируем setuptools<81 после установки requirements
RUN pip install --upgrade "setuptools<81"

# Копируем и устанавливаем скомпилированный wheel из builder
COPY --from=builder /wheels /wheels
RUN if [ -d /wheels ]; then \
      echo "=== Installing wheel ===" && \
      pip install --no-deps --no-cache-dir /wheels/*.whl && \
      echo "=== Checking installed packages ===" && \
      python -c "import sys; print('Python path:', sys.path)" && \
      python -c "import importlib.util; spec = importlib.util.find_spec('apps'); print('apps found:', spec)" || echo "apps NOT found!"; \
    fi

# Копируем необходимые файлы Django проекта
# ВРЕМЕННО: копируем apps напрямую, пока не разберёмся с wheel
COPY --from=builder /src/deploy/docker/compiled_app/src/manage.py /app/manage.py
COPY --from=builder /src/deploy/docker/compiled_app/src/config /app/config
COPY --from=builder /src/deploy/docker/compiled_app/src/core /app/core
COPY --from=builder /src/deploy/docker/compiled_app/src/scripts /app/scripts
COPY --from=builder /src/deploy/docker/compiled_app/src/apps /app/apps

# Копируем entrypoint
COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

# Environment переменные
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

EXPOSE 8000

ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]