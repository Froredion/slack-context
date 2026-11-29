FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1
RUN pip install --no-cache-dir "mcp>=1.9,<2" "pyyaml>=6"
WORKDIR /opt/sidecar
COPY prototype/ prototype/
COPY server.py .
COPY visible.json /opt/case/visible.json
EXPOSE 8000
CMD ["python", "-u", "server.py"]
