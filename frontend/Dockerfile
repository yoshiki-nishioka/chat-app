# Frontend Dockerfile with Python HTTP Server
# Note: React app should be built locally before docker build
# Run: npm run build
# Using Python instead of Nginx to avoid Docker image pull issues with Netskope

FROM python:3.10-slim

# Copy Netskope certificate
COPY netskope.crt /usr/local/share/ca-certificates/netskope.crt

# Update CA certificates
RUN apt-get update && \
    apt-get install -y ca-certificates && \
    update-ca-certificates && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Set environment variables for pip to use system certificates
ENV PIP_CERT=/etc/ssl/certs/ca-certificates.crt
ENV REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt

# Install aiohttp for async HTTP server
RUN pip install --no-cache-dir aiohttp

# Copy pre-built React app
COPY dist /app/dist

# Copy server script
COPY server.py /app/

# Expose port 80
EXPOSE 80

# Start server
CMD ["python", "server.py"]
