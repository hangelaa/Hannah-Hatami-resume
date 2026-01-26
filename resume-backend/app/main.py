# app/main.py - نسخه بدون SQLAlchemy
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import List, Dict
from datetime import datetime
import json
import uuid
import asyncio

# ==================== Models ====================
class ProjectRequest(BaseModel):
    name: str
    email: EmailStr
    project_title: str
    description: str
    experience_level: str = "مبتدی"

# ==================== Fake Database ====================
class SimpleDB:
    def __init__(self):
        self.requests: List[Dict] = []
        self.online_users = 0
        # اضافه کردن یک درخواست نمونه
        self.add_request({
            "name": "نمونه",
            "email": "sample@test.com",
            "project_title": "پروژه تست",
            "description": "این یک نمونه است",
            "experience_level": "متوسط"
        })
    
    def add_request(self, request_data: dict):
        request_id = str(uuid.uuid4())[:8]
        request_data.update({
            "id": request_id,
            "created_at": datetime.now().isoformat(),
            "status": "pending"
        })
        self.requests.append(request_data)
        print(f"✅ درخواست جدید ثبت شد: {request_data['name']}")
        return request_data
    
    def get_all_requests(self, password: str = ""):
        if password != "admin123":
            return []
        return self.requests
    
    def delete_request(self, request_id: str, password: str = ""):
        if password != "admin123":
            return False
        self.requests = [r for r in self.requests if r["id"] != request_id]
        return True

db = SimpleDB()

# ==================== WebSocket Manager ====================
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        db.online_users = len(self.active_connections)
        await self.broadcast_online_count()
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            db.online_users = len(self.active_connections)
            asyncio.create_task(self.broadcast_online_count())
    
    async def broadcast_online_count(self):
        message = {"type": "online_count", "count": db.online_users}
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
    version="2.0.0"
)

# CORS Middleware - مهم!
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # اجازه به همه (برای تست)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== API Endpoints ====================
@app.get("/")
def read_root():
    return {
        "message": "✅ Backend API کار می‌کند",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat(),
        "requests_count": len(db.requests),
        "online_users": db.online_users
    }

@app.post("/request-project")
async def submit_request(request: ProjectRequest):
    try:
        request_data = request.dict()
        saved_request = db.add_request(request_data)
        
        return {
            "status": "success",
            "message": "✅ درخواست شما با موفقیت ثبت شد",
            "data": saved_request
        }
    except Exception as e:
        print(f"❌ خطا در ثبت درخواست: {e}")
        raise HTTPException(status_code=500, detail="خطای سرور")

@app.get("/admin/requests")
def get_all_requests(password: str = ""):
    if password != "admin123":
        raise HTTPException(status_code=401, detail="❌ رمز عبور نامعتبر")
    
    return {
        "status": "success",
        "count": len(db.requests),
        "data": db.requests
    }

@app.delete("/admin/requests/{request_id}")
def delete_request(request_id: str, password: str = ""):
    if password != "admin123":
        raise HTTPException(status_code=401, detail="❌ رمز عبور نامعتبر")
    
    if db.delete_request(request_id, password):
        return {"status": "success", "message": f"✅ درخواست {request_id} حذف شد"}
    else:
        raise HTTPException(status_code=404, detail="درخواست پیدا نشد")

@app.get("/online-count")
def get_online_count():
    return {"online_count": db.online_users}

# ==================== WebSocket ====================
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # فقط اتصال رو نگه دار
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_json({"type": "pong", "count": db.online_users})
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# ==================== Health Check ====================
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }
# ==================== Admin Status Update ====================
# ==================== Admin Status Update ====================
@app.put("/admin/requests/{request_id}/status")
def update_request_status(
    request_id: str,  # توجه: string نه int
    status: str,
    password: str = ""
):
    if password != "admin123":
        raise HTTPException(status_code=401, detail="❌ رمز عبور نامعتبر")
    
    # جستجوی درخواست
    for i, request in enumerate(db.requests):
        if str(request["id"]) == str(request_id):  # مقایسه به صورت string
            db.requests[i]["status"] = status
            print(f"✅ وضعیت درخواست {request_id} به {status} تغییر کرد")
            
            return {
                "status": "success",
                "message": f"✅ وضعیت درخواست به {status} تغییر کرد",
                "data": db.requests[i]
            }
    
    raise HTTPException(status_code=404, detail=f"درخواست {request_id} پیدا نشد")

# ==================== Delete Endpoint ====================
@app.delete("/admin/requests/{request_id}")
def delete_request(
    request_id: str,  # توجه: string نه int
    password: str = ""
):
    if password != "admin123":
        raise HTTPException(status_code=401, detail="❌ رمز عبور نامعتبر")
    
    initial_length = len(db.requests)
    db.requests = [r for r in db.requests if str(r["id"]) != str(request_id)]
    
    if len(db.requests) < initial_length:
        print(f"✅ درخواست {request_id} حذف شد")
        return {
            "status": "success", 
            "message": f"✅ درخواست {request_id} حذف شد"
        }
    else:
        raise HTTPException(status_code=404, detail=f"درخواست {request_id} پیدا نشد")

# ==================== Run Server ====================
if __name__ == "__main__":
    import uvicorn
    
    print("=" * 60)
    print("🚀 سرور رزومه بک‌اند در حال راه‌اندازی...")
    print(f"📅 زمان: {datetime.now().strftime('%Y/%m/%d %H:%M:%S')}")
    print(f"🌐 آدرس: http://localhost:8000")
    print(f"📚 مستندات: http://localhost:8000/docs")
    print(f"🔌 WebSocket: ws://localhost:8000/ws")
    print("=" * 60)
    
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)