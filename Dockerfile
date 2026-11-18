FROM python:3.12-slim

# System deps for building native extensions; also pull the zlib security fix
# (CVE-2026-85091) that the slim base image lags on
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc g++ && \
    apt-get install -y --no-install-recommends --only-upgrade zlib1g && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies first (layer cache)
COPY pyproject.toml requirements.txt ./
RUN pip install --no-cache-dir .

# Copy application code
COPY . .

# Re-install in editable mode so the CLI entrypoint picks up local code
RUN pip install --no-cache-dir -e . pytest

# Default results directory
RUN mkdir -p /app/reports
ENV TRADINGAGENTS_RESULTS_DIR=/app/reports

# Drop privileges: create appuser, give them /app and the home dir tradingagents writes to
RUN useradd --create-home appuser \
 && install -d -m 0755 -o appuser -g appuser /home/appuser/.tradingagents \
 && chown -R appuser:appuser /app
USER appuser

ENTRYPOINT ["tradingagents"]
CMD ["--help"]
