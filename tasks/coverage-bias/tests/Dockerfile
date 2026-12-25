# The grader's own image. The agent never runs here. Of the agent's container, only /app is copied in.
FROM python@sha256:f77ac9e44ae96ef2c90b8053ea08c31f8be030f824196b0ae4db6d462c84e51f
RUN pip install --no-cache-dir --only-binary=:all: numpy==1.26.4 scipy==1.13.1
WORKDIR /app
COPY . /tests/
RUN chmod -R go-rwx /tests && mkdir -p /app /logs/verifier
