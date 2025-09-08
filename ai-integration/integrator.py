import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import pickle
import os
import logging
from datetime import datetime
import json

logger = logging.getLogger(__name__)

class AIIntegrator:
    def __init__(self, model_dir='models'):
        """Initialize AI integrator with machine learning models."""
        self.model_dir = model_dir
        self.anomaly_detector = None
        self.threat_classifier = None
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.is_trained = False
        
        # Create model directory if it doesn't exist
        os.makedirs(model_dir, exist_ok=True)
        
        # Try to load existing models
        self.load_models()
    
    def prepare_features(self, log_data):
        """Extract features from log data for ML models."""
        features = []
        
        if isinstance(log_data, pd.DataFrame):
            for _, row in log_data.iterrows():
                features.append(self._extract_single_features(row.to_dict()))
        else:
            features.append(self._extract_single_features(log_data))
        
        return np.array(features)
    
    def _extract_single_features(self, log_entry):
        """Extract numerical features from a single log entry."""
        features = []
        
        # Status code
        status_code = int(log_entry.get('status_code', 200)) if str(log_entry.get('status_code', 200)).isdigit() else 200
        features.append(status_code)
        
        # Hour of day
        try:
            timestamp = log_entry.get('timestamp', '')
            if ':' in timestamp:
                hour = int(timestamp.split(':')[0].split()[-1])
            else:
                hour = datetime.now().hour
        except:
            hour = 12
        features.append(hour)
        
        # Path length
        path = log_entry.get('path', '/')
        features.append(len(path))
        
        # Method encoding (GET=1, POST=2, PUT=3, DELETE=4, others=0)
        method = log_entry.get('method', 'GET').upper()
        method_map = {'GET': 1, 'POST': 2, 'PUT': 3, 'DELETE': 4}
        features.append(method_map.get(method, 0))
        
        # User agent length
        user_agent = log_entry.get('user_agent', '')
        features.append(len(user_agent))
        
        # IP features (simple heuristics)
        ip = log_entry.get('ip', '127.0.0.1')
        if ip.startswith('192.168.') or ip.startswith('10.') or ip.startswith('172.'):
            is_private = 1
        else:
            is_private = 0
        features.append(is_private)
        
        # Suspicious patterns
        suspicious_patterns = ['/admin', '/wp-admin', '/../', 'script', 'SELECT', 'UNION', 'DROP']
        suspicious_score = sum(1 for pattern in suspicious_patterns if pattern.lower() in path.lower())
        features.append(suspicious_score)
        
        return features
    
    def train_anomaly_detector(self, training_data):
        """Train anomaly detection model."""
        try:
            features = self.prepare_features(training_data)
            
            # Scale features
            features_scaled = self.scaler.fit_transform(features)
            
            # Train Isolation Forest
            self.anomaly_detector = IsolationForest(
                contamination=0.1,  # Expect 10% anomalies
                random_state=42,
                n_estimators=100
            )
            
            self.anomaly_detector.fit(features_scaled)
            
            logger.info(f"Trained anomaly detector on {len(features)} samples")
            return True
            
        except Exception as e:
            logger.error(f"Error training anomaly detector: {e}")
            return False
    
    def train_threat_classifier(self, training_data, labels):
        """Train threat classification model."""
        try:
            features = self.prepare_features(training_data)
            
            # Scale features
            features_scaled = self.scaler.fit_transform(features)
            
            # Encode labels
            labels_encoded = self.label_encoder.fit_transform(labels)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                features_scaled, labels_encoded, test_size=0.2, random_state=42
            )
            
            # Train Random Forest classifier
            self.threat_classifier = RandomForestClassifier(
                n_estimators=100,
                random_state=42,
                max_depth=10
            )
            
            self.threat_classifier.fit(X_train, y_train)
            
            # Evaluate model
            y_pred = self.threat_classifier.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            
            logger.info(f"Trained threat classifier with {accuracy:.2f} accuracy")
            logger.info(f"Training samples: {len(X_train)}, Test samples: {len(X_test)}")
            
            self.is_trained = True
            return True
            
        except Exception as e:
            logger.error(f"Error training threat classifier: {e}")
            return False
    
    def detect_anomalies(self, log_data):
        """Detect anomalies in log data."""
        if self.anomaly_detector is None:
            return []
        
        try:
            features = self.prepare_features(log_data)
            features_scaled = self.scaler.transform(features)
            
            predictions = self.anomaly_detector.predict(features_scaled)
            anomaly_scores = self.anomaly_detector.score_samples(features_scaled)
            
            anomalies = []
            if isinstance(log_data, pd.DataFrame):
                for i, (_, row) in enumerate(log_data.iterrows()):
                    if predictions[i] == -1:  # Anomaly detected
                        anomalies.append({
                            'log_entry': row.to_dict(),
                            'anomaly_score': float(anomaly_scores[i]),
                            'severity': 'high' if anomaly_scores[i] < -0.5 else 'medium'
                        })
            else:
                if predictions[0] == -1:
                    anomalies.append({
                        'log_entry': log_data,
                        'anomaly_score': float(anomaly_scores[0]),
                        'severity': 'high' if anomaly_scores[0] < -0.5 else 'medium'
                    })
            
            return anomalies
            
        except Exception as e:
            logger.error(f"Error detecting anomalies: {e}")
            return []
    
    def classify_threat(self, log_data):
        """Classify threat type in log data."""
        if self.threat_classifier is None or not self.is_trained:
            return None
        
        try:
            features = self.prepare_features(log_data)
            features_scaled = self.scaler.transform(features)
            
            prediction = self.threat_classifier.predict(features_scaled)[0]
            probabilities = self.threat_classifier.predict_proba(features_scaled)[0]
            
            threat_type = self.label_encoder.inverse_transform([prediction])[0]
            confidence = float(max(probabilities))
            
            return {
                'threat_type': threat_type,
                'confidence': confidence,
                'all_probabilities': dict(zip(
                    self.label_encoder.classes_,
                    [float(p) for p in probabilities]
                ))
            }
            
        except Exception as e:
            logger.error(f"Error classifying threat: {e}")
            return None
    
    def analyze_log_entry(self, log_entry):
        """Comprehensive analysis of a log entry."""
        results = {
            'timestamp': datetime.now().isoformat(),
            'log_entry': log_entry,
            'anomaly_detected': False,
            'threat_classification': None,
            'risk_score': 0.0,
            'recommendations': []
        }
        
        # Anomaly detection
        anomalies = self.detect_anomalies(log_entry)
        if anomalies:
            results['anomaly_detected'] = True
            results['anomaly_score'] = anomalies[0]['anomaly_score']
            results['risk_score'] += 0.5
        
        # Threat classification
        threat_result = self.classify_threat(log_entry)
        if threat_result:
            results['threat_classification'] = threat_result
            if threat_result['confidence'] > 0.7:
                results['risk_score'] += 0.3
        
        # Rule-based analysis
        rule_score = self._apply_rules(log_entry)
        results['risk_score'] += rule_score
        
        # Generate recommendations
        results['recommendations'] = self._generate_recommendations(results)
        
        return results
    
    def _apply_rules(self, log_entry):
        """Apply rule-based threat detection."""
        score = 0.0
        
        status_code = str(log_entry.get('status_code', 200))
        path = log_entry.get('path', '').lower()
        method = log_entry.get('method', 'GET').upper()
        
        # High-risk patterns
        if status_code in ['401', '403']:
            score += 0.3
        
        if any(pattern in path for pattern in ['/admin', '/wp-admin', '/../', 'etc/passwd']):
            score += 0.4
        
        if any(pattern in path for pattern in ['script', 'select', 'union', 'drop', 'insert']):
            score += 0.5
        
        if method in ['PUT', 'DELETE'] and 'admin' in path:
            score += 0.3
        
        return min(score, 1.0)  # Cap at 1.0
    
    def _generate_recommendations(self, analysis_results):
        """Generate security recommendations based on analysis."""
        recommendations = []
        
        if analysis_results['risk_score'] > 0.7:
            recommendations.append("High risk detected - immediate investigation required")
            recommendations.append("Consider blocking source IP temporarily")
        
        if analysis_results['anomaly_detected']:
            recommendations.append("Anomalous behavior detected - review access patterns")
        
        if analysis_results.get('threat_classification', {}).get('confidence', 0) > 0.8:
            recommendations.append(f"High confidence threat classification - implement specific countermeasures")
        
        log_entry = analysis_results['log_entry']
        if str(log_entry.get('status_code', 200)) in ['401', '403']:
            recommendations.append("Authentication failure detected - monitor for brute force attacks")
        
        return recommendations
    
    def save_models(self):
        """Save trained models to disk."""
        try:
            if self.anomaly_detector:
                with open(os.path.join(self.model_dir, 'anomaly_detector.pkl'), 'wb') as f:
                    pickle.dump(self.anomaly_detector, f)
            
            if self.threat_classifier:
                with open(os.path.join(self.model_dir, 'threat_classifier.pkl'), 'wb') as f:
                    pickle.dump(self.threat_classifier, f)
            
            with open(os.path.join(self.model_dir, 'scaler.pkl'), 'wb') as f:
                pickle.dump(self.scaler, f)
            
            if self.is_trained:
                with open(os.path.join(self.model_dir, 'label_encoder.pkl'), 'wb') as f:
                    pickle.dump(self.label_encoder, f)
            
            logger.info("Models saved successfully")
            
        except Exception as e:
            logger.error(f"Error saving models: {e}")
    
    def load_models(self):
        """Load trained models from disk."""
        try:
            anomaly_path = os.path.join(self.model_dir, 'anomaly_detector.pkl')
            if os.path.exists(anomaly_path):
                with open(anomaly_path, 'rb') as f:
                    self.anomaly_detector = pickle.load(f)
                logger.info("Loaded anomaly detector")
            
            classifier_path = os.path.join(self.model_dir, 'threat_classifier.pkl')
            if os.path.exists(classifier_path):
                with open(classifier_path, 'rb') as f:
                    self.threat_classifier = pickle.load(f)
                logger.info("Loaded threat classifier")
            
            scaler_path = os.path.join(self.model_dir, 'scaler.pkl')
            if os.path.exists(scaler_path):
                with open(scaler_path, 'rb') as f:
                    self.scaler = pickle.load(f)
                logger.info("Loaded scaler")
            
            encoder_path = os.path.join(self.model_dir, 'label_encoder.pkl')
            if os.path.exists(encoder_path):
                with open(encoder_path, 'rb') as f:
                    self.label_encoder = pickle.load(f)
                self.is_trained = True
                logger.info("Loaded label encoder")
            
        except Exception as e:
            logger.warning(f"Could not load existing models: {e}")
    
    def generate_training_data(self, num_samples=1000):
        """Generate synthetic training data for demonstration."""
        np.random.seed(42)
        
        training_data = []
        labels = []
        
        # Generate normal traffic
        for _ in range(int(num_samples * 0.7)):
            entry = {
                'ip': f"192.168.1.{np.random.randint(1, 255)}",
                'method': np.random.choice(['GET', 'POST'], p=[0.8, 0.2]),
                'path': np.random.choice(['/home', '/about', '/contact', '/api/data'], p=[0.4, 0.3, 0.2, 0.1]),
                'status_code': np.random.choice([200, 201, 304], p=[0.8, 0.1, 0.1]),
                'user_agent': 'Mozilla/5.0 (compatible browser)',
                'timestamp': f"2025-01-{np.random.randint(1, 28):02d} {np.random.randint(0, 24):02d}:{np.random.randint(0, 60):02d}:00"
            }
            training_data.append(entry)
            labels.append('normal')
        
        # Generate suspicious traffic
        for _ in range(int(num_samples * 0.2)):
            entry = {
                'ip': f"{np.random.randint(1, 255)}.{np.random.randint(1, 255)}.{np.random.randint(1, 255)}.{np.random.randint(1, 255)}",
                'method': np.random.choice(['GET', 'POST', 'PUT', 'DELETE']),
                'path': np.random.choice(['/admin', '/wp-admin', '/../etc/passwd', '/admin/login']),
                'status_code': np.random.choice([401, 403, 404], p=[0.4, 0.3, 0.3]),
                'user_agent': 'suspicious_bot_user_agent',
                'timestamp': f"2025-01-{np.random.randint(1, 28):02d} {np.random.randint(0, 24):02d}:{np.random.randint(0, 60):02d}:00"
            }
            training_data.append(entry)
            labels.append('suspicious')
        
        # Generate malicious traffic
        for _ in range(int(num_samples * 0.1)):
            entry = {
                'ip': f"{np.random.randint(1, 255)}.{np.random.randint(1, 255)}.{np.random.randint(1, 255)}.{np.random.randint(1, 255)}",
                'method': 'POST',
                'path': np.random.choice(['/api/admin', '/admin/users', '/admin/delete_all']),
                'status_code': np.random.choice([401, 403, 500]),
                'user_agent': 'malicious_script',
                'timestamp': f"2025-01-{np.random.randint(1, 28):02d} {np.random.randint(0, 24):02d}:{np.random.randint(0, 60):02d}:00"
            }
            training_data.append(entry)
            labels.append('malicious')
        
        return pd.DataFrame(training_data), labels

# Hook to server for ML