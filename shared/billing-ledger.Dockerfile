FROM python@sha256:f77ac9e44ae96ef2c90b8053ea08c31f8be030f824196b0ae4db6d462c84e51f AS base
RUN pip install --no-cache-dir --only-binary=:all: numpy==1.26.4 scipy==1.13.1

# The policy code makes the examples in this stage and does not reach the final image.
FROM base AS examples
WORKDIR /build
COPY task.py policy.py example.py /build/
RUN for i in 1 2 3; do python3 example.py $i examples/$i; done

FROM base
RUN mkdir -p /app /logs
WORKDIR /app
COPY --from=examples /build/examples /app/examples
