# n8n Bug Bounty Recon Automation

Automated reconnaissance pipeline for bug bounty hunting using n8n workflow automation.

## 🚀 Quick Start

### 1. Clone and Configure
```bash
# Copy environment file
cp .env.example .env

# Edit .env and set your credentials
# - Change N8N_BASIC_AUTH_PASSWORD
# - Verify DISCORD_WEBHOOK_URL
# - Add API keys (optional)
```

### 2. Add Your Targets
```bash
# Edit config/targets.txt with your in-scope domains
nano config/targets.txt
```

### 3. Build and Run
```bash
# Build the custom image (includes all recon tools)
docker-compose build

# Start n8n
docker-compose up -d

# Check logs
docker-compose logs -f
```

### 4. Import the Workflow
1. Open n8n at `http://localhost:5678`
2. Login with credentials from `.env`
3. Go to **Workflows** → **Import from File**
4. Select `workflows/recon-pipeline.json`
5. **Activate** the workflow

### 5. Run a Scan

**Option A: Manual Trigger**
- Click "Execute Workflow" in n8n

**Option B: Webhook**
```bash
curl -X POST "http://localhost:5678/webhook/recon" \
  -H "Content-Type: application/json" \
  -d '{"target": "example.com"}'
```

---

## 📁 Project Structure

```
MCP-n8n/
├── Dockerfile              # n8n + recon tools
├── docker-compose.yml      # Container setup
├── .env.example            # Environment template
├── workflows/
│   └── recon-pipeline.json # Main workflow
├── config/
│   ├── targets.txt         # Target domains
│   ├── scope.yaml          # Detailed scope config
│   └── nuclei-config.yaml  # Nuclei settings
├── scripts/                # Helper scripts
├── data/                   # Scan results (persistent)
└── README.md
```

---

## 🔄 Pipeline Phases

| Phase | Tool(s) | Description |
|-------|---------|-------------|
| 1. Subdomain Enumeration | subfinder, crt.sh | Discover subdomains |
| 2. Live Host Detection | httpx | Find live web servers |
| 3. Port Scanning | naabu | Discover open ports |
| 4. URL Discovery | waybackurls, gau | Find historical endpoints |
| 5. Vulnerability Scan | nuclei | Detect vulnerabilities |
| 6. Notification | Discord | Alert on findings |

---

## 🛠️ Installed Tools

The Docker image includes:

| Tool | Purpose |
|------|---------|
| subfinder | Subdomain enumeration |
| httpx | HTTP probing & tech detection |
| nuclei | Vulnerability scanning |
| naabu | Port scanning |
| katana | Web crawling |
| waybackurls | Archive URL fetching |
| gau | GetAllUrls |
| nmap | Network scanning |
| anew | Deduplication |
| unfurl | URL parsing |

---

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `N8N_BASIC_AUTH_USER` | n8n login username | admin |
| `N8N_BASIC_AUTH_PASSWORD` | n8n login password | changeme |
| `DISCORD_WEBHOOK_URL` | Discord notifications | - |
| `EXECUTIONS_TIMEOUT` | Max scan time (seconds) | 3600 |

### Scope Configuration

Edit `config/scope.yaml` to define:
- In-scope domains (wildcards supported)
- Out-of-scope exclusions
- Scan intensity settings
- Nuclei template selection

---

## 📊 Results

Scan results are saved to `/data/recon/` (mapped to `./data/recon/` on host).

Each scan produces a JSON file:
```
data/recon/example_com_scan_1234567890.json
```

---

## 🔔 Discord Notifications

The workflow sends two types of notifications:

1. **Scan Summary** - Stats for every completed scan
2. **Critical Alerts** - Detailed alerts for critical/high findings

---

## 🔒 Security Notes

- **Change default credentials** in `.env`
- **Only scan authorized targets** - modify `config/targets.txt`
- **Review scope.yaml** exclusions before scanning
- Container runs as root (required for nmap/naabu)

---

## 🐛 Troubleshooting

### Container won't start
```bash
docker-compose logs n8n-recon
```

### Tools not found
```bash
docker exec -it n8n-recon which subfinder httpx nuclei
```

### Workflow errors
- Check n8n execution logs in the UI
- Verify target is accessible
- Check Discord webhook URL is valid

### Increase timeout for large scans
```bash
# In .env
EXECUTIONS_TIMEOUT=7200  # 2 hours
```

---

## 📝 License

For educational and authorized security testing only.

**Always obtain proper authorization before scanning any target.**
