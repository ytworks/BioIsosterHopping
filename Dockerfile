FROM python:3.12-slim
WORKDIR /opt/biohop
ENV UV_PYTHON_DOWNLOADS=never UV_NO_CACHE=1
RUN python -m pip install --no-cache-dir uv==0.12.23
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
COPY src/ src/
COPY LICENSE README.md ./
RUN uv sync --locked --no-dev --no-editable && .venv/bin/biohop validate
ENV PATH="/opt/biohop/.venv/bin:$PATH"
WORKDIR /work
ENTRYPOINT ["biohop"]
CMD ["--help"]
