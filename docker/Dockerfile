FROM python:3.14-slim AS dev

ARG UID=1000
ARG GID=1000
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_LINK_MODE=copy \
    PATH=/opt/venv/bin:$PATH

# git: `make exercise` reads an exercise's starting state from a commit.
# make: tests/test_makefile.py runs the Makefile with a stand-in for Docker.
RUN apt-get update \
 && apt-get install -y --no-install-recommends git make \
 && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv \
 && groupadd --gid $GID app \
 && useradd --uid $UID --gid $GID --create-home app \
 && mkdir -p /opt/venv /app \
 && chown app:app /opt/venv /app

USER app
WORKDIR /app

# Dependencies first, for layer caching. The project itself is bind-mounted at /app.
COPY --chown=app:app pyproject.toml uv.lock* ./
COPY --chown=app:app packages/harness/pyproject.toml packages/harness/
RUN uv sync --no-install-workspace

CMD ["sleep", "infinity"]
