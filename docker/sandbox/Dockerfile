# Sandbox image for running untrusted, LLM-generated tests.
# Build: docker build -t cs440-test-agent-sandbox:1 docker/sandbox
#
# The host runner adds the isolation at `docker run` time: no network,
# read-only root filesystem, size-limited tmpfs, CPU/memory/process limits,
# all capabilities dropped, and a non-root user. No host environment
# variables or credentials are passed in.
FROM python:3.12.8-slim

RUN pip install --no-cache-dir \
    pytest==8.3.4 \
    pytest-cov==6.0.0 \
    pytest-timeout==2.3.1 \
    coverage==7.6.10

COPY driver.py sandbox_plugin.py /opt/sandbox/

ENV PYTHONPATH=/opt/sandbox \
    PYTHONDONTWRITEBYTECODE=1 \
    HOME=/tmp

USER 65534:65534
ENTRYPOINT ["python", "/opt/sandbox/driver.py"]
