FROM quay.io/unstructured-io/unstructured:latest
USER root
RUN wget https://bootstrap.pypa.io/get-pip.py && python3 get-pip.py && python3 -m pip install "mcp[cli]" pydantic

COPY mcp_unstructured_server.py /app/mcp_unstructured_server.py
ENTRYPOINT ["python3", "/app/mcp_unstructured_server.py"]
