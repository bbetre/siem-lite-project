import numpy as np
from typing import Dict, List
from collections import defaultdict, deque
from datetime import datetime
import json
import os

class AnomalyDetector:
    """Detect anomalies using statistical analysis and simple ML"""
    
    def __init__(self):
        self.request_baseline = {
            'path_frequency': defaultdict(int),
            'ip_frequency': defaultdict(int),
            'status_frequency': defaultdict(int),
            'method_frequency': defaultdict(int),
        }
        
        # Store recent requests for baseline calculation
        self.recent_requests = deque(maxlen=10000)
        
        # Store statistics for each feature
        self.feature_stats = {
            'bytes': {'mean': 0, 'std': 1},
            'path_length': {'mean': 0, 'std': 1},
            'query_length': {'mean': 0, 'std': 1},
        }
        
        self.trained = False
        self.anomaly_threshold = 2.5  # Standard deviations from mean
        
    def train_initial_model(self):
        """Train initial model (can be enhanced with historical data)"""
        # Initialize with default baseline values
        self.feature_stats = {
            'bytes': {'mean': 5000, 'std': 3000},
            'path_length': {'mean': 20, 'std': 15},
            'query_length': {'mean': 50, 'std': 40},
        }
        self.trained = True
        print("Anomaly detector initialized")
    
    def is_anomaly(self, log_data: Dict) -> bool:
        """Determine if a log entry is anomalous"""
        if not log_data:
            return False
        
        # Update baseline
        self._update_baseline(log_data)
        
        # Extract features
        features = self._extract_features(log_data)
        
        # Calculate anomaly score
        anomaly_score = self._calculate_anomaly_score(features, log_data)
        
        return anomaly_score > self.anomaly_threshold
    
    def _extract_features(self, log_data: Dict) -> Dict:
        """Extract numerical features from log data"""
        path = log_data.get('path', '')
        query = log_data.get('query', '')
        bytes_sent = log_data.get('bytes', 0)
        
        return {
            'bytes': bytes_sent,
            'path_length': len(path),
            'query_length': len(query),
        }
    
    def _calculate_anomaly_score(self, features: Dict, log_data: Dict) -> float:
        """Calculate anomaly score based on multiple factors"""
        score = 0.0
        
        # Statistical deviation for numerical features
        for feature_name, value in features.items():
            if feature_name in self.feature_stats:
                mean = self.feature_stats[feature_name]['mean']
                std = self.feature_stats[feature_name]['std']
                
                if std > 0:
                    deviation = abs(value - mean) / std
                    score += deviation
        
        # Frequency-based anomalies
        path = log_data.get('path', '')
        ip = log_data.get('ip', '')
        status = log_data.get('status', 0)
        method = log_data.get('method', '')
        
        # Rare path
        if self.request_baseline['path_frequency'][path] < 5:
            score += 1.0
        
        # Rare IP (new or infrequent visitor)
        if self.request_baseline['ip_frequency'][ip] < 3:
            score += 0.5
        
        # Unusual status code
        if status >= 400:
            score += 1.0
        
        # Unusual HTTP method
        if method not in ['GET', 'POST', 'HEAD']:
            score += 1.5
        
        # Very long query string (potential attack)
        if features['query_length'] > 200:
            score += 2.0
        
        # Unusual path patterns
        suspicious_chars = ['..', '<', '>', '|', ';', '`', '$', '(', ')']
        if any(char in path for char in suspicious_chars):
            score += 2.0
        
        return score
    
    def _update_baseline(self, log_data: Dict):
        """Update baseline statistics with new log data"""
        self.recent_requests.append(log_data)
        
        # Update frequency counters
        self.request_baseline['path_frequency'][log_data.get('path', '')] += 1
        self.request_baseline['ip_frequency'][log_data.get('ip', '')] += 1
        self.request_baseline['status_frequency'][log_data.get('status', 0)] += 1
        self.request_baseline['method_frequency'][log_data.get('method', '')] += 1
        
        # Update feature statistics every 100 requests
        if len(self.recent_requests) % 100 == 0:
            self._recalculate_stats()
    
    def _recalculate_stats(self):
        """Recalculate statistical baseline from recent requests"""
        if len(self.recent_requests) < 10:
            return
        
        bytes_list = []
        path_lengths = []
        query_lengths = []
        
        for req in self.recent_requests:
            bytes_list.append(req.get('bytes', 0))
            path_lengths.append(len(req.get('path', '')))
            query_lengths.append(len(req.get('query', '')))
        
        # Update mean and std for each feature
        self.feature_stats['bytes'] = {
            'mean': np.mean(bytes_list) if bytes_list else 0,
            'std': np.std(bytes_list) if bytes_list else 1
        }
        
        self.feature_stats['path_length'] = {
            'mean': np.mean(path_lengths) if path_lengths else 0,
            'std': np.std(path_lengths) if path_lengths else 1
        }
        
        self.feature_stats['query_length'] = {
            'mean': np.mean(query_lengths) if query_lengths else 0,
            'std': np.std(query_lengths) if query_lengths else 1
        }
        
        # Ensure std is never zero
        for feature in self.feature_stats:
            if self.feature_stats[feature]['std'] == 0:
                self.feature_stats[feature]['std'] = 1
    
    def get_baseline_summary(self) -> Dict:
        """Get summary of current baseline"""
        return {
            'total_requests': len(self.recent_requests),
            'unique_paths': len(self.request_baseline['path_frequency']),
            'unique_ips': len(self.request_baseline['ip_frequency']),
            'feature_stats': self.feature_stats
        }
