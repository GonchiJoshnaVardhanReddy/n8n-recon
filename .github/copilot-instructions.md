# Copilot Instructions for n8n Bug Bounty Recon

Automated bug bounty reconnaissance pipeline using n8n workflow automation with Docker.

## Architecture

```
Docker Container (n8n + recon tools)
├── n8n workflow engine (port 5678)
├── Go-based recon tools (subfinder, httpx, nuclei, naabu, katana, etc.)
├── SQLite database for n8n state
└── Persistent volume for scan results (/data/recon/)
```

**Pipeline Flow:**
Trigger → Subdomain Enum → Live Hosts → Port Scan → URL Discovery → Vuln Scan → Discord Alert

## Commands

```bash
# Build and start
docker-compose build && docker-compose up -d

# View logs
docker-compose logs -f n8n-recon

# Execute recon via webhook
curl -X POST "http://localhost:5678/webhook/recon" \
  -H "Content-Type: application/json" \
  -d '{"target": "example.com"}'

# Test single tool inside container
docker exec n8n-recon subfinder -version

# Shell into container for debugging
docker exec -it n8n-recon bash
```

## Workflow Code Node Pattern

All workflow Code nodes in `workflows/*.json` follow this structure:

```javascript
const { execSync } = require('child_process');
const scanData = $input.first().json;

// Run recon tool with timeout
const result = execSync('tool -flags', { 
  timeout: 300000,
  maxBuffer: 50 * 1024 * 1024 
}).toString().trim();

// Update results
scanData.results.newField = result.split('\n');
return { json: scanData };
```

**Key patterns:**
- Always read input via `$input.first().json`
- Use `execSync` with explicit timeout (5-30 min depending on phase)
- Pipe tool output through `|| true` to prevent failures from stopping pipeline
- JSON output mode (`-json`) preferred for parsing

## Adding New Tools

1. Add Go tool to `Dockerfile`:
   ```dockerfile
   RUN go install -v github.com/author/tool@latest
   ```
2. Rebuild: `docker-compose build --no-cache`
3. Add Code node to workflow using pattern above

## Configuration

**Required in `.env`:**
- `N8N_BASIC_AUTH_PASSWORD` - Change from default
- `DISCORD_WEBHOOK_URL` - Notifications

**Scope rules in `config/scope.yaml`:**
- `includes` - Wildcard patterns for in-scope targets
- `excludes` - Never scan (*.gov, *.edu, etc.)
- `nuclei.skip_tags` - Templates to skip (dos, fuzz, intrusive)

## Data Paths

| Location | Contents |
|----------|----------|
| `./data/recon/` | Scan result JSON files |
| `./data/sqlite/n8n.db` | n8n workflow state |
| `/config/` (container) | Read-only config mount |
| `/data/wordlists/` (container) | SecLists wordlists |

## Available Workflows

| Workflow | Webhook | Purpose |
|----------|---------|---------|
| `recon-pipeline.json` | `/webhook/recon` | Full recon pipeline (subdomains → vulns) |
| `focused-vuln-scan.json` | `/webhook/vuln-scan` | Targeted vuln scan (xss, sqli, lfi, ssrf, cve) |
| `subdomain-monitor.json` | `/webhook/monitor-subdomains` | Scheduled monitoring + diff alerts |
| `directory-fuzzing.json` | `/webhook/fuzz` | Directory/file discovery with ffuf |

**Webhook examples:**
```bash
# Full recon
curl -X POST "http://localhost:5678/webhook/recon" -d '{"target": "example.com"}'

# Focused XSS scan
curl -X POST "http://localhost:5678/webhook/vuln-scan" -d '{"target": "https://example.com", "scanType": "xss"}'

# Directory fuzzing
curl -X POST "http://localhost:5678/webhook/fuzz" -d '{"target": "https://example.com", "wordlist": "directories"}'
```

## Workflow Node Patterns

**All workflows use this trigger structure:**
```
Webhook/Manual Trigger → Merge → Initialize → [Processing Nodes] → Discord Notify
```

**Conditional branching (IF node):**
```javascript
// Check for critical findings
leftValue: "={{ $json.summary.criticalFindings.length }}"
rightValue: 0
operator: "gt"
```

**Multi-target iteration (subdomain-monitor):**
```javascript
// Return array to process each target separately
return targets.map(target => ({ json: { target, monitorId, timestamp } }));
```
