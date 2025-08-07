FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Copy your project files into the container
COPY requirements.txt /app/

# Install curl and your other dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends curl && \
    pip install --upgrade pip && \
    pip install -r requirements.txt && \
    rm -rf /var/lib/apt/lists/*

# Copy your project files into the container
COPY . .


# Default command (can be overridden by docker-compose)
#CMD ["rasa", "run", "--enable-api", "--cors", "*"]
#CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

# Copy and make your startup script executable
COPY start.sh /app/start.sh
RUN chmod +x /app/start.sh

# Expose necessary ports
EXPOSE 5005 5055 8000

# Run the startup script
CMD ["/app/start.sh"]
