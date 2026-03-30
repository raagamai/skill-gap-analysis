import os

files_content = {
    'backend/app.py': '''from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import DevelopmentConfig
from models import db
from routes.auth import auth_bp
from routes.analysis import analysis_bp
from routes.progress import progress_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(DevelopmentConfig)
    db.init_app(app)
    CORS(app)
    JWTManager(app)
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(analysis_bp)
    app.register_blueprint(progress_bp)
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Resource not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Internal server error'}), 500
    
    @app.route('/api/health', methods=['GET'])
    def health():
        return jsonify({'status': 'Backend is running'}), 200
    
    with app.app_context():
        db.create_all()
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
''',
    'backend/config.py': '''import os
from datetime import timedelta

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'mysql+pymysql://root:@localhost/skill_gap_analysis')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'your-secret-key-2024')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=30)

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False
''',
    'backend/requirements.txt': '''Flask==2.3.0
Flask-SQLAlchemy==3.0.3
Flask-JWT-Extended==4.4.4
Flask-CORS==4.0.0
python-dotenv==1.0.0
mysql-connector-python==8.0.33
Werkzeug==2.3.0
''',
    'backend/.env': '''DATABASE_URL=mysql+pymysql://root:@localhost/skill_gap_analysis
JWT_SECRET_KEY=your-secret-key-2024
FLASK_ENV=development
''',
    'backend/routes/__init__.py': '',
    'backend/services/__init__.py': '',
    'README.md': '''# Skill Gap Analyzer

A web application for identifying skill gaps and getting personalized learning recommendations.

## Features
- User Registration & Login
- Skill Gap Analysis
- Match Percentage Calculation
- Learning Resource Recommendations
- Progress Tracking
- Personalized Roadmaps

## Tech Stack
- Backend: Flask (Python)
- Frontend: HTML5, CSS3, JavaScript
- Database: MySQL

## Setup
See README in backend and frontend folders.
'''
}

# Create directories
os.makedirs('backend/routes', exist_ok=True)
os.makedirs('backend/services', exist_ok=True)
os.makedirs('frontend/css', exist_ok=True)
os.makedirs('frontend/js', exist_ok=True)

# Create files
for filepath, content in files_content.items():
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w') as f:
        f.write(content)
    print(f'✅ Created: {filepath}')

print('\n🎉 All basic files created! Now paste the remaining code from the provided blocks.')