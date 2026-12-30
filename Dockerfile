FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY requirements.txt .
RUN pip install --no-cache-dir 'pip>=26.3.1,<27' && pip install --no-cache-dir -r requirements.txt && useradd --create-home ledger
COPY agent ./agent
COPY rag ./rag
COPY config/knowledge_draft.md ./config/knowledge_draft.md
COPY generate_draft.py .
RUN mkdir -p /app/data/agent_memory && chown -R ledger:ledger /app/data
USER ledger
EXPOSE 8000
CMD ["uvicorn", "agent.api:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
