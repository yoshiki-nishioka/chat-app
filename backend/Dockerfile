FROM python:3.10-slim

# Copy Netskope certificate
COPY backend/netskope.crt /usr/local/share/ca-certificates/netskope.crt

# Update CA certificates
RUN apt-get update && \
    apt-get install -y ca-certificates && \
    update-ca-certificates && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install dependencies
COPY backend/requirements.txt .
# Set pip to use the system certificates
ENV PIP_CERT=/etc/ssl/certs/ca-certificates.crt
ENV REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend application code
COPY backend/ .

# Copy frontend files
COPY frontend/ /app/frontend

# Expose port
EXPOSE 5000

# Run the application
CMD ["python", "app.py"]
