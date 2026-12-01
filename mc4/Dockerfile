# Mandated base image (checked by layer identity at grading time).
FROM rocm/pytorch:rocm10.0_ubuntu26.04_py3.14_pytorch_release_2.13.0

WORKDIR /app

COPY app/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Weights ship inside the image: no network access at evaluation time.
COPY models/qwen3-1.7b /models/qwen3-1.7b

COPY app/ /app/
RUN mkdir -p /app/output

ENV HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false

# No service, no port: the harness execs `python3 /app/app.py ...` per task.
CMD ["sleep", "infinity"]
