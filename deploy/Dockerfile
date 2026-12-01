FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
COPY deploy/requirements.txt /app/deploy/requirements.txt
RUN pip install -r /app/deploy/requirements.txt
COPY . /app
ENV G15_CLOUD=1 G15_UPLOAD_DIR=/persistent/uploads PORT=8501
EXPOSE 8501
CMD ["python", "deploy/start.py"]
