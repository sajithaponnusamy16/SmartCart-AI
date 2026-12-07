Here is the complete technology stack used in the SmartCart AI application (C:\Users\Lenovo\SmartCart_AI, currently running at http://127.0.0.1:5000):

1. Backend & Security
Python 3.10 + Flask (3.0.3) & Werkzeug (3.0.4) — application factory, REST APIs, and Jinja2 server-rendered templates (app/init.py)
Flask-Login (0.6.3) — user session management and role-based access control (customer vs admin)
Flask-WTF (1.2.1) — CSRF protection (CSRFProtect) and secure cookie settings (config.py)
2. Database & Data Layer
SQLite (default at instance/smartcart.db)
SQLAlchemy (2.0.35) & Flask-SQLAlchemy (3.1.1) — normalized relational models (portable to PostgreSQL or MySQL via DATABASE_URL)
3. AI, Machine Learning & NLP
Scikit-learn (1.5.2) — TF-IDF content similarity, cosine similarity collaborative filtering, and K-Means customer clustering
Pandas (2.2.3) & NumPy (1.26.4) — RFM customer scoring, catalog analytics, and Bayesian rating reliability scoring
Custom Grounded AI Modules (app/ai/):
Hybrid recommendations (recommendations.py)
Review sentiment & feature extraction (nlp_reviews.py)
Purchase history & upgrade assistant (purchase_assistant.py)
Database-grounded shopping chatbot (chatbot.py)
RFM + K-Means segmentation (segmentation.py)
4. Analytics, Imagery & Power BI Integration
Plotly (5.24.1) — interactive charts in the Admin BI Dashboard
OpenPyXL (3.1.5) + CSV — exports 8 Power BI-ready datasets and a multi-sheet Excel workbook (SmartCart_AI_PowerBI_Workbook.xlsx) for Power BI Desktop (Power Query & DAX)
Pillow (10.4.0) & Matplotlib (3.9.2) — local studio product & hero asset generation (scripts/generate_studio_assets.py)
5. Frontend & UI
HTML5, CSS3 (smartcart.css), and Vanilla JavaScript (ES6+) (smartcart.js)
Bootstrap (5.3.3) — responsive grid, offcanvas filter drawer, and UI components
Lucide Icons (0.460.0) & Google Fonts (Inter, Plus Jakarta Sans) (base.html)
6. Testing
Pytest (8.3.3) — automated test suite covering catalog, filters, auth, checkout, AI/NLP, analytics, and Power BI exports (tests/)

(Note: The separate workspace currently open in your editor, C:\Users\Lenovo\Documents\SmartCart_AI, uses a lighter stack: Python 3.10, Flask 3.1.0, python-dotenv, Requests, Werkzeug, SQLite (sqlite3), HTML5/CSS3/Vanilla JS with generated SVGs and Pytest.)