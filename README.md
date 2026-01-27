-- Interactive Online Resume
A full-stack resume project with FastAPI backend and HTML/CSS frontend.

-- Features
Responsive Resume - HTML/CSS design

Project Request Form - Contact form with validation

Admin Dashboard - Manage requests with JWT auth

Real-time Users - WebSocket live counter

FastAPI Backend - Python REST API

-- Quick Start
1. Clone & Setup
bash
git clone https://github.com/hangelaa/Hannah-Hatami-resume.git
cd Hannah-Hatami-resume
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
2. Run Backend
bash
cd app
python main.py
# Server: http://localhost:8000
# Docs: http://localhost:8000/docs
3. Open Frontend
Use Live Server to open Resume.html

Or open directly in browser

-- Project Structure
text
frontend/     # HTML, CSS, JS files
app/          # FastAPI backend
  ├── main.py        # API endpoints
  ├── auth.py        # JWT authentication
  └── models.py      # Data models
images/       # Static images
🔗 Key Links (After Deployment)
Resume: your-domain.com/Resume.html

Request Form: your-domain.com/Request.html

Admin Panel: your-domain.com/admin.html

API Docs: your-domain.com/docs

-- Admin Access
Username: admin

Password: admin123

Access: your-domain.com/admin.html

-- Deployment Options
Liara.ir (Iran)
Upload ZIP file to Liara

Set command: cd app && uvicorn main:app --host=0.0.0.0 --port=$PORT

PythonAnywhere
Upload project files

Configure WSGI to point to app/main.py

-- Tech Stack
Frontend: HTML5, CSS3, JavaScript

Backend: FastAPI, WebSocket

Auth: JWT Tokens

Database: In-memory (SQLite ready)

Hannah Hatami
GitHub: @hangelaa
Email: hatamihaana188@gmail.com
