#!/usr/bin/env python3
"""
Bug Bounty Recon Dashboard
A simple Flask app to view and manage reconnaissance results
"""

import os
import json
import glob
from datetime import datetime
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

RECON_DIR = os.environ.get('RECON_DIR', '/data/recon')

def get_all_scans():
    """Get all scan results from the recon directory"""
    scans = []
    pattern = os.path.join(RECON_DIR, '*.json')
    
    for filepath in glob.glob(pattern):
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
                scans.append({
                    'file': os.path.basename(filepath),
                    'target': data.get('target', 'Unknown'),
                    'scanId': data.get('scanId', ''),
                    'timestamp': data.get('timestamp', ''),
                    'status': data.get('status', 'unknown'),
                    'stats': {
                        'subdomains': len(data.get('results', {}).get('subdomains', [])),
                        'liveHosts': len(data.get('results', {}).get('liveHosts', [])),
                        'ports': len(data.get('results', {}).get('ports', [])),
                        'vulnerabilities': len(data.get('results', {}).get('vulnerabilities', []))
                    }
                })
        except Exception as e:
            print(f"Error reading {filepath}: {e}")
    
    # Sort by timestamp descending
    scans.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
    return scans

def get_scan_details(filename):
    """Get detailed results for a specific scan"""
    filepath = os.path.join(RECON_DIR, filename)
    if not os.path.exists(filepath):
        return None
    
    with open(filepath, 'r') as f:
        return json.load(f)

def get_dashboard_stats():
    """Get aggregated statistics for the dashboard"""
    scans = get_all_scans()
    
    total_vulns = 0
    critical_count = 0
    high_count = 0
    unique_targets = set()
    
    for scan in scans:
        unique_targets.add(scan['target'])
        
        # Load full scan for vuln severity counts
        details = get_scan_details(scan['file'])
        if details:
            vulns = details.get('results', {}).get('vulnerabilities', [])
            total_vulns += len(vulns)
            for v in vulns:
                if v.get('severity') == 'critical':
                    critical_count += 1
                elif v.get('severity') == 'high':
                    high_count += 1
    
    return {
        'totalScans': len(scans),
        'uniqueTargets': len(unique_targets),
        'totalVulnerabilities': total_vulns,
        'criticalFindings': critical_count,
        'highFindings': high_count
    }

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/api/stats')
def api_stats():
    """API endpoint for dashboard statistics"""
    return jsonify(get_dashboard_stats())

@app.route('/api/scans')
def api_scans():
    """API endpoint for all scans"""
    return jsonify(get_all_scans())

@app.route('/api/scans/<filename>')
def api_scan_details(filename):
    """API endpoint for specific scan details"""
    # Security: prevent path traversal
    if '..' in filename or '/' in filename or '\\' in filename:
        return jsonify({'error': 'Invalid filename'}), 400
    
    details = get_scan_details(filename)
    if details is None:
        return jsonify({'error': 'Scan not found'}), 404
    
    return jsonify(details)

@app.route('/api/vulnerabilities')
def api_vulnerabilities():
    """API endpoint for all vulnerabilities across scans"""
    all_vulns = []
    
    for scan in get_all_scans():
        details = get_scan_details(scan['file'])
        if details:
            vulns = details.get('results', {}).get('vulnerabilities', [])
            for v in vulns:
                v['target'] = scan['target']
                v['scanId'] = scan['scanId']
                all_vulns.append(v)
    
    # Sort by severity
    severity_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3, 'info': 4}
    all_vulns.sort(key=lambda x: severity_order.get(x.get('severity', 'info'), 5))
    
    return jsonify(all_vulns)

@app.route('/api/subdomains')
def api_subdomains():
    """API endpoint for all discovered subdomains"""
    all_subs = {}
    
    for scan in get_all_scans():
        details = get_scan_details(scan['file'])
        if details:
            target = scan['target']
            subs = details.get('results', {}).get('subdomains', [])
            if target not in all_subs:
                all_subs[target] = set()
            all_subs[target].update(subs)
    
    # Convert sets to lists
    return jsonify({k: list(v) for k, v in all_subs.items()})

if __name__ == '__main__':
    port = int(os.environ.get('DASHBOARD_PORT', 3000))
    app.run(host='0.0.0.0', port=port, debug=False)
