# n8n Bug Bounty Recon Automation - Project State

## Project Overview
Automated bug bounty reconnaissance pipeline using n8n workflow automation.

## Architecture
```
TRIGGERS (Manual/Webhook) 
    → Subdomain Enumeration (subfinder, amass, crt.sh)
    → Live Host Check (httpx)
    → Port Scanning (naabu)
    → Tech Fingerprinting (httpx -tech)
    → URL Discovery (waybackurls, gau, katana)
    → Vulnerability Scanning (nuclei)
    → Discord Notifications
```

## Configuration
- **Deployment**: Self-hosted Docker
- **Storage**: SQLite (file-based)
- **Notifications**: Discord webhook
- **Scan Intensity**: Normal (balanced)
- **Triggers**: Manual + Webhook (no auto-schedule)

## Project Structure
```
MCP-n8n/
├── Dockerfile              # n8n + recon tools image
├── docker-compose.yml      # Container orchestration
├── .env                    # Environment variables (create from .env.example)
├── .env.example            # Template for environment variables
├── workflows/
│   └── recon-pipeline.json # Main n8n workflow (import this)
├── config/
│   ├── targets.txt         # In-scope domains (one per line)
│   ├── nuclei-config.yaml  # Nuclei scanner configuration
│   └── scope.yaml          # Detailed scope definition
├── scripts/
│   └── install-tools.sh    # Tool installation script
├── data/                   # Persistent data (SQLite, results)
├── README.md               # Full documentation
└── .github/
    └── copilot-instructions.md  # AI assistant context
```

## Current State
- [x] Project structure created
- [x] Dockerfile with recon tools
- [x] docker-compose.yml
- [x] .env.example with Discord webhook
- [x] n8n workflow JSON (all 6 phases)
- [x] targets/scope configuration
- [x] README.md documentation
- [x] copilot-instructions.md

## ✅ PROJECT COMPLETE

## Key Decisions Made
1. SQLite for storage - zero setup, portable, easy backup
2. Tools run directly in n8n container - simplest setup
3. Discord for notifications - webhook already configured
4. Normal scan intensity - balanced speed/stealth

## Discord Webhook
Configured and ready to use.

## Resume Instructions
To continue building this project, complete the remaining items in "Current State" above.
