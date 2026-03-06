FROM python:3.11-slim
WORKDIR /app

# Copy requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy everything else, including agents.py and server.py
COPY . .

# Run the uvicorn server reading the PORT env var, fallback to 8080
CMD uvicorn server:app --host 0.0.0.0 --port ${PORT:-8080}
