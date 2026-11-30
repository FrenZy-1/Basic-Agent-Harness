FROM python:3.12-alpine

# Only install Docker CLI (to spawn sibling containers)
RUN apk add --no-cache docker-cli

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY executor.py .

EXPOSE 5000

CMD ["python", "executor.py"]