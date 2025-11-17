FROM postgres:15-alpine

# Copy Netskope certificate first
COPY netskope.crt /usr/local/share/ca-certificates/netskope.crt

# Install ca-certificates package (if not already present) and update certificates
# Need to do this before any other apk operations
RUN mkdir -p /etc/ssl/certs && \
    cat /usr/local/share/ca-certificates/netskope.crt >> /etc/ssl/certs/ca-certificates.crt && \
    update-ca-certificates 2>/dev/null || true

# Set environment variables for PostgreSQL
ENV POSTGRES_DB=chatapp
ENV POSTGRES_USER=chatuser
ENV POSTGRES_PASSWORD=chatpass

# Expose PostgreSQL port
EXPOSE 5432
