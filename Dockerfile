FROM node:22-bookworm-slim AS ui
WORKDIR /ui
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app/backend
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn==23.0.0
COPY backend/ ./
COPY --from=ui /ui/dist /app/frontend/dist
ENV HTTPS_ONLY=1 DATABASE_URL=sqlite:////data/roundbook.db PYTHONUNBUFFERED=1
RUN mkdir -p /data
EXPOSE 8080
CMD ["sh","-c","flask --app app db upgrade && exec gunicorn --workers 1 --threads 2 --timeout 120 --bind 0.0.0.0:${PORT:-8080} production:app"]
