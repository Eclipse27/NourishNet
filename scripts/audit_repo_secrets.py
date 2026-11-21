"""Audit script to scan repository files for secrets, tokens, credentials, and sensitive files."""

import os
import re

PATTERNS = [
    re.compile(r'(?i)(api[_-]?key|secret|password|auth[_-]?token|private[_-]?key)\s*[:=]\s*["\'][^"\']{8,}'),
    re.compile(r'ghp_[a-zA-Z0-9]{36}'),
    re.compile(r'github_pat_[a-zA-Z0-9]{82}'),
    re.compile(r'AIza[0-9A-Za-z-_]{35}')
]

EXCLUDE_DIRS = {'.venv', 'venv', '__pycache__', '.pytest_cache', '.git'}

def scan_repository():
    findings = []
    total_files = 0

    for root, dirs, files in os.walk('.'):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for f in files:
            total_files += 1
            if f.startswith('.env') or f.endswith(('.pem', '.key', '.pfx', '.p12')):
                findings.append((os.path.join(root, f), 'Sensitive filename pattern'))
            p = os.path.join(root, f)
            if f.endswith(('.py', '.json', '.md', '.csv', '.yaml', '.yml', '.txt', '.sh', '.bat')):
                try:
                    with open(p, 'r', encoding='utf-8', errors='ignore') as fl:
                        for line_no, line in enumerate(fl, 1):
                            # Skip pattern definitions inside this audit script itself
                            if 'audit_repo_secrets.py' in p:
                                continue
                            for pat in PATTERNS:
                                if pat.search(line):
                                    findings.append((p, f'Line {line_no}: {line.strip()[:60]}...'))
                except Exception as e:
                    findings.append((p, f'Read error: {e}'))

    print(f'Scanned {total_files} files.')
    if findings:
        print(f'WARNING: {len(findings)} potential sensitive findings:')
        for path, reason in findings:
            print(f'  {path}: {reason}')
    else:
        print('ZERO SECRETS OR SENSITIVE CREDENTIALS DETECTED ACROSS ALL REPOSITORY FILES.')

if __name__ == '__main__':
    scan_repository()
