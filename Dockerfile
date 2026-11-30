FROM ghcr.io/open-webui/open-webui:latest

# DB driver + embedding model for vector search
RUN pip install --break-system-packages \
    psycopg2-binary \
    sentence-transformers \
    requests