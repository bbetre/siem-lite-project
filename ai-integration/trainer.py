#!/usr/bin/env python3
"""AI Model Trainer for SIEM Lite."""

import os
import sys
import logging
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from integrator import AIIntegrator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def train_models():
    """Train AI models with synthetic data."""
    logger.info("Starting AI model training...")
    
    try:
        # Initialize AI integrator
        ai_integrator = AIIntegrator()
        
        # Generate training data
        logger.info("Generating training data...")
        training_data, labels = ai_integrator.generate_training_data(num_samples=2000)
        
        logger.info(f"Generated {len(training_data)} training samples with {len(set(labels))} classes")
        logger.info(f"Class distribution: {dict(zip(*zip(*[(label, labels.count(label)) for label in set(labels)])))}") 
        
        # Train anomaly detector
        logger.info("Training anomaly detector...")
        if ai_integrator.train_anomaly_detector(training_data):
            logger.info("✅ Anomaly detector trained successfully")
        else:
            logger.error("❌ Failed to train anomaly detector")
        
        # Train threat classifier
        logger.info("Training threat classifier...")
        if ai_integrator.train_threat_classifier(training_data, labels):
            logger.info("✅ Threat classifier trained successfully")
        else:
            logger.error("❌ Failed to train threat classifier")
        
        # Save models
        logger.info("Saving trained models...")
        ai_integrator.save_models()
        
        # Test the models
        logger.info("Testing trained models...")
        test_model_performance(ai_integrator, training_data, labels)
        
        logger.info("🎉 Model training completed successfully!")
        
    except Exception as e:
        logger.error(f"Error during training: {e}")
        raise

def test_model_performance(ai_integrator, test_data, true_labels):
    """Test the performance of trained models."""
    logger.info("Testing model performance...")
    
    try:
        # Test a few samples
        test_samples = test_data.head(10)
        
        for idx, (_, row) in enumerate(test_samples.iterrows()):
            log_entry = row.to_dict()
            true_label = true_labels[idx]
            
            # Run comprehensive analysis
            results = ai_integrator.analyze_log_entry(log_entry)
            
            logger.info(f"Sample {idx + 1}:")
            logger.info(f"  True label: {true_label}")
            logger.info(f"  Anomaly detected: {results['anomaly_detected']}")
            logger.info(f"  Risk score: {results['risk_score']:.2f}")
            
            if results['threat_classification']:
                predicted_label = results['threat_classification']['threat_type']
                confidence = results['threat_classification']['confidence']
                logger.info(f"  Predicted label: {predicted_label} (confidence: {confidence:.2f})")
            
            if results['recommendations']:
                logger.info(f"  Recommendations: {', '.join(results['recommendations'][:2])}")
            
            logger.info("")
    
    except Exception as e:
        logger.error(f"Error during testing: {e}")

def main():
    """Main function."""
    print("🚀 SIEM Lite AI Model Trainer")
    print("=" * 40)
    
    # Create models directory if it doesn't exist
    models_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models')
    os.makedirs(models_dir, exist_ok=True)
    
    try:
        train_models()
        print("\n✅ Training completed successfully!")
        print(f"📁 Models saved to: {models_dir}")
        print("🔥 Your SIEM system is now ready with AI capabilities!")
        
    except KeyboardInterrupt:
        print("\n⚠️ Training interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Training failed: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
