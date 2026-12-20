# Python/Django REST Framework用 Dockerfile
# ステージ構成:
#   base: 本番・開発で共通の OS パッケージと本番依存（requirements.txt）
#   dev : 開発用。requirements-dev.txt（pytest など）を追加し、runserver で自動リロードする
#   prod: 本番用。dev 依存は入れず gunicorn で起動する（--target 未指定時はこのステージになる）

FROM python:3.13-slim AS base

RUN mkdir /backend
WORKDIR /backend

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/backend/app

RUN apt-get update && apt-get install -y \
    build-essential \
    default-libmysqlclient-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --upgrade pip
COPY requirements.txt ./
RUN pip install -r requirements.txt


FROM base AS dev

COPY requirements-dev.txt ./
RUN pip install -r requirements-dev.txt

COPY . .

# コード変更を検知して自動で再起動する
CMD ["python", "app/manage.py", "runserver", "0.0.0.0:8000"]


FROM base AS prod

COPY . .

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
