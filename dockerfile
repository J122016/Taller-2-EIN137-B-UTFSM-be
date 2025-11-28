FROM python:3.11-slim
WORKDIR /app

# Install system dependencies needed for Pillow and others (optional but good practice)
# We don't need much here, but if using custom fonts, they'd go here.
# RUN apt-get update && apt-get install -y --no-install-recommends \
#     libfreetype6-dev \
#     libjpeg62-turbo-dev \
#     zlib1g-dev \
#     && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY microservice.py .
# COPY test.py . # Assuming test.py will be copied, though not run in production

EXPOSE 8000
CMD ["uvicorn", "microservice:app", "--host", "0.0.0.0", "--port", "8000"]

# To build and run the Docker container:
# docker build -t contact-manager-backend .
# docker run -d -p 8000:8000 contact-manager-backend