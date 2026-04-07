FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir -i https://pypi.org/simple pip
COPY requirements.txt .
RUN pip install --no-cache-dir -i https://pypi.org/simple -r requirements.txt
COPY . .
ENV PORT=3000
EXPOSE 3000
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
