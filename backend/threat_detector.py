import re
from typing import Dict, List
from collections import defaultdict
from datetime import datetime, timedelta

class ThreatDetector:
    """Detect common web security threats"""
    
    def __init__(self):
        # SQL Injection patterns
        self.sql_patterns = [
            r"(\bunion\b.*\bselect\b)",
            r"(\bor\b\s*\d+\s*=\s*\d+)",
            r"(\band\b\s*\d+\s*=\s*\d+)",
            r"(;.*drop\s+table)",
            r"(;.*update\s+\w+\s+set)",
            r"(;.*insert\s+into)",
            r"('.*or.*'.*=.*')",
            r"(exec\s*\()",
            r"(execute\s*\()",
            r"(benchmark\s*\()",
            r"(sleep\s*\()",
            r"(waitfor\s+delay)",
            r"(--|\#|\/\*)",
        ]
        
        # XSS patterns
        self.xss_patterns = [
            r"(<script[^>]*>.*</script>)",
            r"(<script[^>]*>)",
            r"(javascript:)",
            r"(onerror\s*=)",
            r"(onload\s*=)",
            r"(onclick\s*=)",
            r"(<iframe[^>]*>)",
            r"(<embed[^>]*>)",
            r"(<object[^>]*>)",
            r"(document\.cookie)",
            r"(document\.write)",
            r"(eval\s*\()",
        ]
        
        # Path traversal patterns
        self.path_traversal_patterns = [
            r"(\.\.\/)",
            r"(\.\.\\)",
            r"(%2e%2e%2f)",
            r"(%2e%2e\/)",
            r"(\.\.%2f)",
            r"(%252e%252e%252f)",
        ]
        
        # Command injection patterns
        self.command_injection_patterns = [
            r"(;.*\b(ls|cat|grep|wget|curl|nc|netcat|bash|sh)\b)",
            r"(\|.*\b(ls|cat|grep|wget|curl)\b)",
            r"(`.*`)",
            r"(\$\(.*\))",
        ]
        
        # File inclusion patterns
        self.file_inclusion_patterns = [
            r"(\.\.\/.*\.php)",
            r"(\.\.\/.*\.asp)",
            r"(\.\.\/.*\.jsp)",
            r"(file:///)",
            r"(php://filter)",
            r"(data://text)",
        ]
        
        # Brute force tracking
        self.failed_logins = defaultdict(list)
        self.request_counts = defaultdict(list)
        
        # Suspicious paths
        self.suspicious_paths = [
            '/admin', '/wp-admin', '/phpmyadmin', '/login', 
            '/administrator', '/.env', '/.git', '/config',
            '/backup', '/db', '/database', '/.aws', 
            '/wp-config.php', '/web.config'
        ]
        
        # Suspicious extensions
        self.suspicious_extensions = [
            '.sql', '.bak', '.old', '.backup', '.env',
            '.git', '.svn', '.config', '.ini', '.log'
        ]
    
    def detect(self, log_data: Dict) -> List[Dict]:
        """Detect threats in parsed log data"""
        threats = []
        
        if not log_data:
            return threats
        
        path = log_data.get('path', '')
        query = log_data.get('query', '')
        full_path = log_data.get('full_path', '')
        method = log_data.get('method', '')
        ip = log_data.get('ip', '')
        status = log_data.get('status', 0)
        user_agent = log_data.get('user_agent', '')
        
        combined = f"{path} {query} {full_path}".lower()
        
        # Check SQL Injection
        for pattern in self.sql_patterns:
            if re.search(pattern, combined, re.IGNORECASE):
                threats.append({
                    'type': 'SQL Injection',
                    'severity': 'high',
                    'pattern': pattern,
                    'description': 'Potential SQL injection attempt detected'
                })
                break
        
        # Check XSS
        for pattern in self.xss_patterns:
            if re.search(pattern, combined, re.IGNORECASE):
                threats.append({
                    'type': 'XSS',
                    'severity': 'high',
                    'pattern': pattern,
                    'description': 'Potential cross-site scripting attempt detected'
                })
                break
        
        # Check Path Traversal
        for pattern in self.path_traversal_patterns:
            if re.search(pattern, combined, re.IGNORECASE):
                threats.append({
                    'type': 'Path Traversal',
                    'severity': 'high',
                    'pattern': pattern,
                    'description': 'Potential path traversal attempt detected'
                })
                break
        
        # Check Command Injection
        for pattern in self.command_injection_patterns:
            if re.search(pattern, combined, re.IGNORECASE):
                threats.append({
                    'type': 'Command Injection',
                    'severity': 'critical',
                    'pattern': pattern,
                    'description': 'Potential command injection attempt detected'
                })
                break
        
        # Check File Inclusion
        for pattern in self.file_inclusion_patterns:
            if re.search(pattern, combined, re.IGNORECASE):
                threats.append({
                    'type': 'File Inclusion',
                    'severity': 'high',
                    'pattern': pattern,
                    'description': 'Potential file inclusion attempt detected'
                })
                break
        
        # Check Suspicious Paths
        for sus_path in self.suspicious_paths:
            if sus_path in path.lower():
                threats.append({
                    'type': 'Suspicious Path',
                    'severity': 'medium',
                    'path': sus_path,
                    'description': f'Access to sensitive path: {sus_path}'
                })
        
        # Check Suspicious Extensions
        for ext in self.suspicious_extensions:
            if path.lower().endswith(ext):
                threats.append({
                    'type': 'Suspicious File Access',
                    'severity': 'medium',
                    'extension': ext,
                    'description': f'Attempt to access sensitive file type: {ext}'
                })
        
        # Check Brute Force (failed logins)
        if status in [401, 403] and any(keyword in path.lower() for keyword in ['login', 'signin', 'auth']):
            self.failed_logins[ip].append(datetime.utcnow())
            self._cleanup_old_records(self.failed_logins[ip])
            
            if len(self.failed_logins[ip]) >= 5:
                threats.append({
                    'type': 'Brute Force',
                    'severity': 'high',
                    'attempts': len(self.failed_logins[ip]),
                    'description': f'Multiple failed login attempts from {ip}'
                })
        
        # Check Rate Limiting (excessive requests)
        self.request_counts[ip].append(datetime.utcnow())
        self._cleanup_old_records(self.request_counts[ip])
        
        if len(self.request_counts[ip]) > 100:  # More than 100 requests per minute
            threats.append({
                'type': 'Rate Limit Exceeded',
                'severity': 'medium',
                'request_count': len(self.request_counts[ip]),
                'description': f'Excessive requests from {ip}'
            })
        
        # Check Suspicious User Agents
        suspicious_ua_keywords = ['sqlmap', 'nikto', 'nmap', 'metasploit', 'burp', 'zap']
        if any(keyword in user_agent.lower() for keyword in suspicious_ua_keywords):
            threats.append({
                'type': 'Suspicious User Agent',
                'severity': 'high',
                'user_agent': user_agent,
                'description': 'Security scanning tool detected'
            })
        
        return threats
    
    def _cleanup_old_records(self, records: List[datetime], minutes: int = 1):
        """Remove records older than specified minutes"""
        cutoff = datetime.utcnow() - timedelta(minutes=minutes)
        while records and records[0] < cutoff:
            records.pop(0)
