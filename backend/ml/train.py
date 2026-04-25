"""
Standalone training script.
Run: python ml/train.py
Creates baseline models from seed data or existing DB data.
"""
import os
import sys
import random
from datetime import date, timedelta

# Add the backend root so Django settings can be found
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from ml.classifier import TransactionClassifier
from ml.anomaly_detector import AnomalyDetector


# ── Seed training data (when no DB data exists) ─────────────────────────────
SAMPLE_DATA = {
    'Food & Dining': [
        'Starbucks coffee', 'McDonald lunch', 'Uber Eats dinner delivery',
        'Grocery store purchase', 'Pizza Hut order', 'Chipotle burrito',
        'Whole Foods Market', 'Wegmans groceries', 'DoorDash food order',
        'Restaurant dinner date', 'Subway sandwich', 'Thai food takeout',
        'Coffee beans online', 'Bakery morning pastry', 'Sushi bar',
    ],
    'Transportation': [
        'Uber ride to office', 'Lyft airport pickup', 'Gas station shell',
        'Monthly metro pass', 'Parking garage downtown', 'Car wash service',
        'Auto insurance payment', 'Oil change service', 'Toll road fee',
        'Bus fare', 'Train ticket purchase', 'Bike repair shop',
    ],
    'Shopping': [
        'Amazon purchase', 'Target household items', 'Walmart shopping',
        'Best Buy electronics', 'Nike shoes online', 'Zara clothing',
        'IKEA furniture', 'Home Depot tools', 'Etsy handmade gift',
        'Costco membership', 'Apple Store accessories', 'Nordstrom sale',
    ],
    'Entertainment': [
        'Netflix monthly subscription', 'Spotify premium', 'Movie theater tickets',
        'Concert tickets Live Nation', 'Steam game purchase', 'Disney Plus',
        'YouTube Premium', 'Bowling night out', 'Gym membership fee',
        'Audible subscription', 'Cable TV bill', 'HBO Max subscription',
    ],
    'Healthcare': [
        'CVS pharmacy prescription', 'Doctor visit copay', 'Dental cleaning',
        'Eye exam optometrist', 'Walgreens medicine', 'Hospital bill payment',
        'Health insurance premium', 'Lab test fee', 'Therapy session',
        'Vitamin supplements', 'Urgent care visit', 'Dermatologist appointment',
    ],
    'Housing': [
        'Monthly rent payment', 'Mortgage payment', 'Property tax',
        'Home insurance premium', 'Plumber repair service', 'Electrician service',
        'Lawn care service', 'Furniture delivery', 'Cleaning service',
        'Pest control service', 'HOA fee', 'Appliance repair',
    ],
    'Utilities': [
        'Electric bill payment', 'Water bill', 'Gas utility bill',
        'Internet service provider', 'Phone bill Verizon', 'Trash collection fee',
        'Sewer bill', 'Cell phone AT&T', 'Solar panel lease', 'Cloud storage bill',
    ],
    'Education': [
        'Udemy online course', 'Coursera subscription', 'Textbook purchase',
        'Tuition payment', 'School supplies', 'SAT prep course',
        'Language learning app', 'Coding bootcamp', 'Workshop registration',
        'Professional certification exam', 'Library late fee', 'Student loan payment',
    ],
    'Travel': [
        'Delta airline ticket', 'Hotel booking Marriott', 'Airbnb reservation',
        'Rental car Hertz', 'Travel insurance', 'Airport lounge access',
        'Luggage purchase', 'Passport renewal fee', 'Cruise booking',
        'Tour guide service', 'Travel adapter purchase', 'Vacation resort',
    ],
    'Other': [
        'ATM withdrawal', 'Bank transfer fee', 'Charity donation',
        'Gift card purchase', 'Pet supplies store', 'Dry cleaning service',
        'Print shop copies', 'Postal service USPS', 'Miscellaneous expense',
        'Car registration fee', 'Legal service fee', 'Tax preparation fee',
    ],
}


def create_seed_data():
    """Generate training data from seed samples."""
    descriptions = []
    labels = []
    for category, examples in SAMPLE_DATA.items():
        for desc in examples:
            descriptions.append(desc)
            labels.append(category)
    return descriptions, labels


class MockTransaction:
    """Mock transaction object for anomaly detector training."""
    def __init__(self, amount, dt):
        self.amount = amount
        self.date = dt


def train_baseline():
    """Train baseline models from seed data."""
    from ml.registry import ModelRegistry
    from ml.ensemble import ForecasterEnsemble
    registry = ModelRegistry()
    
    os.makedirs('ml/models', exist_ok=True)

    print('=' * 60)
    print('Training baseline TransactionClassifier...')
    print('=' * 60)

    descriptions, labels = create_seed_data()
    clf = TransactionClassifier()
    clf.train(descriptions, labels)

    # Test accuracy
    correct = sum(1 for d, l in zip(descriptions, labels) if clf.predict(d)[0] == l)
    accuracy = round(correct / len(labels), 4)
    print(f'Training accuracy: {accuracy*100}%')

    path = 'ml/models/baseline_classifier.pkl'
    clf.save(path)
    registry.log_training('classifier', '1.0.0-baseline', {'accuracy': accuracy}, {'samples': len(labels)})
    print(f'Saved & Registered: {path}')

    print('\n' + '=' * 60)
    print('Training baseline AnomalyDetector...')
    print('=' * 60)

    # Generate synthetic transactions for anomaly detector
    today = date.today()
    mock_txs = []
    for i in range(200):
        amount = round(random.gauss(50, 20), 2)
        dt = today - timedelta(days=random.randint(0, 180))
        mock_txs.append(MockTransaction(max(1.0, amount), dt))

    detector = AnomalyDetector()
    detector.train(mock_txs)
    path = 'ml/models/baseline_anomaly.pkl'
    detector.save(path)
    registry.log_training('anomaly', '1.0.0-baseline', {'status': 'completed'}, {'samples': 200})
    print(f'Saved & Registered: {path}')

    print('\n' + '=' * 60)
    print('Training ensemble Forecaster...')
    print('=' * 60)
    # Synthetic monthly totals (growing with some noise)
    base = 2000
    monthly_totals = [round(base * (1.05**i) + random.randint(-100, 100), 2) for i in range(12)]
    
    ensemble = ForecasterEnsemble()
    metrics = ensemble.backtest(monthly_totals)
    print(f'Forecaster metrics: {metrics}')
    
    registry.log_training('forecaster', '1.0.0-baseline', metrics.get('linear', {}), {'model_type': 'linear'})
    print('✓ Baseline models trained and registered successfully.')


if __name__ == '__main__':
    train_baseline()
