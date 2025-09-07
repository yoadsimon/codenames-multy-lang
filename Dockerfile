FROM python:3.13-alpine
LABEL authors="Schluggi"

WORKDIR /app

COPY codenames /app/codenames
COPY tools /app/tools
COPY requirements.txt /app/requirements.txt

# Install fonts with Hebrew glyphs (DejaVu, FreeFont)
RUN apk add --no-cache ttf-dejavu ttf-freefont

RUN pip install --no-cache-dir --upgrade pip gunicorn eventlet python-bidi
RUN pip install --no-cache-dir --upgrade -r /app/requirements.txt \
    && rm -f /app/requirements.txt

# Generate ONLY bilingual images (English-Hebrew) with proper fonts installed
RUN python tools/words_to_image_bilingual_fast.py

EXPOSE 5000
# Use a single worker to avoid cross-process Socket.IO room issues without a message queue
ENTRYPOINT ["gunicorn", "--worker-class", "eventlet", "-w", "1", "-b", "0.0.0.0:5000", "codenames:app"]
