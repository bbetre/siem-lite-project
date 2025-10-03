import re
import os
from datetime import datetime
from typing import Dict, List, Optional
from urllib.parse import urlparse, parse_qs

class LogParser:
    """Parse and normalize web server logs"""
    
    def __init__(self):
        # Apache/Nginx combined log format pattern
        self.apache_pattern = re.compile(
            r'(?P<ip>[\d\.]+) - - \[(?P<timestamp>[^\]]+)\] '
            r'"(?P<method>\w+) (?P<path>[^\s]+) HTTP/[\d\.]+" '
            r'(?P<status>\d+) (?P<bytes>\d+|-) '
            r'"(?P<referrer>[^"]*)" "(?P<user_agent>[^"]*)"'
        )
        
        # Nginx error log pattern
        self.nginx_error_pattern = re.compile(
            r'(?P<timestamp>[\d/]+ [\d:]+) \[(?P<level>\w+)\] '
            r'(?P<pid>\d+)#(?P<tid>\d+): \*(?P<cid>\d+) '
            r'(?P<message>.*), client: (?P<ip>[\d\.]+)'
        )
        
        self.last_position = {}
    
    def parse(self, log_entry: str) -> Optional[Dict]:
        """Parse a log entry into structured format"""
        # Try Apache/Nginx combined format
        match = self.apache_pattern.match(log_entry.strip())
        if match:
            data = match.groupdict()
            return self._normalize_log(data)
        
        # Try Nginx error format
        match = self.nginx_error_pattern.match(log_entry.strip())
        if match:
            data = match.groupdict()
            return self._normalize_error_log(data)
        
        # Try JSON format
        try:
            import json
            data = json.loads(log_entry)
            return self._normalize_log(data)
        except:
            pass
        
        return None
    
    def _normalize_log(self, data: Dict) -> Dict:
        """Normalize parsed log data"""
        path = data.get('path', '')
        parsed_url = urlparse(path)
        
        return {
            'ip': data.get('ip', ''),
            'timestamp': data.get('timestamp', datetime.utcnow().isoformat()),
            'method': data.get('method', 'GET'),
            'path': parsed_url.path,
            'query': parsed_url.query,
            'query_params': parse_qs(parsed_url.query),
            'status': int(data.get('status', 0)),
            'bytes': int(data.get('bytes', 0)) if data.get('bytes', '-') != '-' else 0,
            'referrer': data.get('referrer', ''),
            'user_agent': data.get('user_agent', ''),
            'full_path': path
        }
    
    def _normalize_error_log(self, data: Dict) -> Dict:
        """Normalize error log data"""
        return {
            'ip': data.get('ip', ''),
            'timestamp': data.get('timestamp', datetime.utcnow().isoformat()),
            'level': data.get('level', 'error'),
            'message': data.get('message', ''),
            'type': 'error'
        }
    
    def read_new_logs(self, log_dir: str) -> List[str]:
        """Read new log entries from log directory"""
        new_entries = []
        
        if not os.path.exists(log_dir):
            return new_entries
        
        for filename in os.listdir(log_dir):
            if not filename.endswith('.log'):
                continue
            
            filepath = os.path.join(log_dir, filename)
            
            # Track file position
            if filepath not in self.last_position:
                self.last_position[filepath] = 0
            
            try:
                with open(filepath, 'r') as f:
                    f.seek(self.last_position[filepath])
                    lines = f.readlines()
                    self.last_position[filepath] = f.tell()
                    new_entries.extend(lines)
            except Exception as e:
                print(f"Error reading {filepath}: {e}")
        
        return new_entries
    
    def parse_user_agent(self, user_agent: str) -> Dict:
        """Extract information from user agent string"""
        bot_patterns = [
            'bot', 'crawler', 'spider', 'scraper', 'curl', 
            'wget', 'python-requests', 'nikto', 'sqlmap'
        ]
        
        is_bot = any(pattern in user_agent.lower() for pattern in bot_patterns)
        
        return {
            'user_agent': user_agent,
            'is_bot': is_bot,
            'is_suspicious': is_bot and any(
                tool in user_agent.lower() 
                for tool in ['nikto', 'sqlmap', 'nmap', 'metasploit']
            )
        }
