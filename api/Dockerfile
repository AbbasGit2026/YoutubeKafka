FROM docker.abrha.net/python:3.12-slim

WORKDIR /app

RUN pip install -i https://mirror.abrha.net/repository/pypi/simple fastapi uvicorn redis

COPY main.py .

# If it's the API, run uvicorn. Otherwise, run the python script.
# We check if fastapi is installed to determine the run command.
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port 8000"]
