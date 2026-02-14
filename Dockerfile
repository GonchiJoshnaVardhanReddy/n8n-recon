# n8n Bug Bounty Recon - Custom Image
# Base: Official n8n image with recon tools installed

FROM n8nio/n8n:latest

USER root

# Install base dependencies
RUN apk add --no-cache \
    bash \
    curl \
    wget \
    git \
    jq \
    bind-tools \
    nmap \
    nmap-scripts \
    python3 \
    py3-pip \
    chromium \
    go \
    gcc \
    musl-dev \
    libpcap-dev \
    masscan \
    whois \
    openssl \
    sqlite \
    nodejs \
    npm \
    && rm -rf /var/cache/apk/*

# Set Go environment
ENV GOPATH=/root/go
ENV PATH=$PATH:/root/go/bin:/usr/local/go/bin

# Install Go-based recon tools - Core
RUN go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest && \
    go install -v github.com/projectdiscovery/httpx/cmd/httpx@latest && \
    go install -v github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest && \
    go install -v github.com/projectdiscovery/naabu/v2/cmd/naabu@latest && \
    go install -v github.com/projectdiscovery/katana/cmd/katana@latest && \
    go install -v github.com/tomnomnom/waybackurls@latest && \
    go install -v github.com/lc/gau/v2/cmd/gau@latest && \
    go install -v github.com/tomnomnom/anew@latest && \
    go install -v github.com/tomnomnom/unfurl@latest

# Install Go-based recon tools - Extended
RUN go install -v github.com/owasp-amass/amass/v4/...@master && \
    go install -v github.com/ffuf/ffuf/v2@latest && \
    go install -v github.com/tomnomnom/assetfinder@latest && \
    go install -v github.com/projectdiscovery/dnsx/cmd/dnsx@latest && \
    go install -v github.com/projectdiscovery/shuffledns/cmd/shuffledns@latest && \
    go install -v github.com/projectdiscovery/notify/cmd/notify@latest && \
    go install -v github.com/hahwul/dalfox/v2@latest && \
    go install -v github.com/projectdiscovery/tlsx/cmd/tlsx@latest && \
    go install -v github.com/tomnomnom/qsreplace@latest && \
    go install -v github.com/tomnomnom/gf@latest && \
    go install -v github.com/projectdiscovery/interactsh/cmd/interactsh-client@latest

# Update nuclei templates
RUN nuclei -update-templates -silent || true

# Install gf patterns (for finding interesting params)
RUN mkdir -p /root/.gf && \
    git clone https://github.com/tomnomnom/gf.git /tmp/gf && \
    cp /tmp/gf/examples/*.json /root/.gf/ && \
    git clone https://github.com/1ndianl33t/Gf-Patterns.git /tmp/gf-patterns && \
    cp /tmp/gf-patterns/*.json /root/.gf/ && \
    rm -rf /tmp/gf /tmp/gf-patterns

# Install Python tools
RUN pip3 install --no-cache-dir --break-system-packages \
    shodan \
    censys \
    dnsrecon \
    sqlmap \
    flask \
    flask-cors

# Create directories for data persistence
RUN mkdir -p /data/recon /data/sqlite /data/nuclei-templates /data/wordlists /app/dashboard

# Download common wordlists
RUN mkdir -p /data/wordlists && \
    wget -q https://raw.githubusercontent.com/danielmiessler/SecLists/master/Discovery/DNS/subdomains-top1million-5000.txt -O /data/wordlists/subdomains-5000.txt && \
    wget -q https://raw.githubusercontent.com/danielmiessler/SecLists/master/Discovery/Web-Content/common.txt -O /data/wordlists/common.txt && \
    wget -q https://raw.githubusercontent.com/danielmiessler/SecLists/master/Discovery/Web-Content/raft-medium-directories.txt -O /data/wordlists/directories.txt && \
    wget -q https://raw.githubusercontent.com/danielmiessler/SecLists/master/Fuzzing/LFI/LFI-Jhaddix.txt -O /data/wordlists/lfi.txt || true

# Copy configuration files
COPY config/nuclei-config.yaml /root/.config/nuclei/config.yaml

# Copy dashboard app
COPY dashboard /app/dashboard

# Set working directory
WORKDIR /data

# Ensure tools are accessible
RUN chmod +x /root/go/bin/*

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD wget --no-verbose --tries=1 --spider http://localhost:5678/healthz || exit 1

USER node

# Expose n8n port and dashboard port
EXPOSE 5678 3000
