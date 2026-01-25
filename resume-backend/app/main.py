from fastapi import FastAPI, Depends, HTTPException, Header, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import asyncio
from datetime import datetime

from app.schemas import ProjectRequest
from app.database import SessionLocal, engine, Base
from app.models import ProjectRequestDB
from app.auth import create_access_token, verify_token, verify_password, hash_password

# ==================== WebSocket Manager ====================
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.online_count = 0
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        self.online_count = len(self.active_connections)
        await self.broadcast_online_count()
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            self.online_count = len(self.active_connections)
            asyncio.create_task(self.broadcast_online_count())
    
    async def broadcast_online_count(self):
        message = {"type": "online_count", "count": self.online_count}
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

# ==================== FastAPI App ====================
app = FastAPI(
    title="Resume Backend API",
    description="Backend for Online Resume Project",
    version="1.0.0"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500", "http://localhost:5500", "*"],  # آدرس frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ساخت جدول‌ها در دیتابیس
Base.metadata.create_all(bind=engine)

# Dependency برای گرفتن session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ==================== WebSocket Endpoint ====================
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()  # فقط connection رو نگه می‌داریم
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/online-count")
async def get_online_count():
    return {"online_count": manager.online_count}

# ==================== Project Request Endpoints ====================
@app.post("/request-project")
def submit_request(request: ProjectRequest, db: Session = Depends(get_db)):
    db_request = ProjectRequestDB(
        name=request.name,
        email=request.email,
        project_title=request.project_title,
        description=request.description,
        experience_level=request.experience_level,
        created_at=datetime.now()
    )
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    return {"status": "success", "data": {
        "id": db_request.id,
        "name": db_request.name,
        "email": db_request.email,
        "project_title": db_request.project_title,
        "description": db_request.description,
        "experience_level": db_request.experience_level,
        "created_at": db_request.created_at.isoformat() if db_request.created_at else None
    }}

# ==================== Admin Authentication ====================
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD_HASH = hash_password("admin123")  # پسورد: admin123

@app.post("/admin/login")
def admin_login(username: str, password: str):
    if username != ADMIN_USERNAME or not verify_password(password, ADMIN_PASSWORD_HASH):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({"sub": username})
    return {"access_token": token, "token_type": "bearer"}

# Dependency برای ادمین
def get_current_admin(authorization: str = Header(...)):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid token")
    token = authorization[7:]
    payload = verify_token(token)
    if not payload or payload.get("sub") != ADMIN_USERNAME:
        raise HTTPException(status_code=401, detail="Invalid token")
    return payload

# ==================== Admin Endpoints ====================
@app.get("/admin/requests")
def get_all_requests(
    db: Session = Depends(get_db), 
    admin: dict = Depends(get_current_admin),
    skip: int = 0, 
    limit: int = 100
):
    requests = db.query(ProjectRequestDB).offset(skip).limit(limit).all()
    return requests

@app.get("/admin/requests/{request_id}")
def get_request_by_id(
    request_id: int, 
    db: Session = Depends(get_db), 
    admin: dict = Depends(get_current_admin)
):
    request = db.query(ProjectRequestDB).filter(ProjectRequestDB.id == request_id).first()
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    return request

@app.delete("/admin/requests/{request_id}")
def delete_request(
    request_id: int, 
    db: Session = Depends(get_db), 
    admin: dict = Depends(get_current_admin)
):
    request = db.query(ProjectRequestDB).filter(ProjectRequestDB.id == request_id).first()
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    db.delete(request)
    db.commit()
    return {"status": "success", "message": "Request deleted successfully"}

@app.put("/admin/requests/{request_id}/status")
def update_request_status(
    request_id: int, 
    status: str,  # مثلاً: "pending", "reviewed", "completed", "rejected"
    db: Session = Depends(get_db), 
    admin: dict = Depends(get_current_admin)
):
    request = db.query(ProjectRequestDB).filter(ProjectRequestDB.id == request_id).first()
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    # برای مدل فعلی که status فیلد ندارد، می‌توانید models.py را آپدیت کنید
    # اگر می‌خواهید status داشته باشید، اول models.py را آپدیت کنید
    return {"status": "success", "message": "Status update endpoint ready"}

# ==================== Health Check ====================
@app.get("/")
def read_root():
    return {
        "message": "Resume Backend API is running",
        "version": "1.0.0",
        "endpoints": {
            "submit_request": "POST /request-project",
            "admin_login": "POST /admin/login",
            "get_requests": "GET /admin/requests",
            "websocket": "WS /ws",
            "online_count": "GET /online-count"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)