FROM python:3.12-slim
WORKDIR /lab
RUN pip install --no-cache-dir redis==5.2.1 'psycopg[binary]==3.2.9'
ENV PYTHONPATH=/lab/services/producer:/lab/services/worker:/lab/scripts PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY services services
COPY scripts scripts
