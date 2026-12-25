FROM python@sha256:f77ac9e44ae96ef2c90b8053ea08c31f8be030f824196b0ae4db6d462c84e51f
RUN pip install --no-cache-dir --only-binary=:all: numpy==1.26.4 scipy==1.13.1
RUN mkdir -p /app /logs
WORKDIR /app
# The generator and the scoring rule are public. Only the instances drawn at grading time are unknown.
COPY task.py example.py /app/
RUN python3 example.py 1 /app/example
