# Docker image for the Star Classification Workshop.
# Build:  make docker-build      (or: docker build -t yso-workshop .)
# Run:    make docker-run        (see the README for details)

FROM python:3.12-slim

# MPLBACKEND=Agg: there is no screen inside the container, so plots are only saved to files.
# HOME and MPLCONFIGDIR point to /tmp so the code can also run as your own (non-root) user.
ENV MPLBACKEND=Agg \
    HOME=/tmp \
    MPLCONFIGDIR=/tmp/matplotlib \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install the Python packages first, so this slow step is cached when only the code changes.
# pyregion (needed by aplpy) has no ready-made package for ARM Linux (e.g. Apple silicon Macs),
# so a C compiler is installed to build it, then removed again to keep the image small.
COPY YSOClassification_starter/requirements.txt /tmp/requirements.txt
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential \
    && pip install --no-cache-dir -r /tmp/requirements.txt \
    && apt-get purge -y --auto-remove build-essential \
    && rm -rf /var/lib/apt/lists/*

# The workshop code and data
WORKDIR /workshop
COPY . /workshop

# By default, run the starter version of the code
WORKDIR /workshop/YSOClassification_starter
CMD ["python", "main.py"]
