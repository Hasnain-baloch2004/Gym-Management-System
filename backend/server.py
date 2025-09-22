from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, date
from dateutil.relativedelta import relativedelta

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="Gym Management System")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Define Models
class Client(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    full_name: str
    phone: str
    join_date: date
    monthly_fee: float
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ClientCreate(BaseModel):
    full_name: str
    phone: str
    join_date: date
    monthly_fee: float

class ClientUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    monthly_fee: Optional[float] = None

class Payment(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_id: str
    year: int
    month: int
    amount_paid: float
    payment_date: date
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PaymentCreate(BaseModel):
    client_id: str
    year: int
    month: int
    amount_paid: float
    payment_date: date

class ClientWithStatus(BaseModel):
    id: str
    full_name: str
    phone: str
    join_date: date
    monthly_fee: float
    created_at: datetime
    status: str  # active, due, inactive
    last_payment_month: Optional[str] = None
    months_due: int = 0

class DashboardStats(BaseModel):
    total_clients: int
    active_clients: int
    due_clients: int
    inactive_clients: int
    monthly_revenue: float
    total_revenue: float

# Helper Functions
def get_client_status(client: dict, payments: List[dict]) -> tuple:
    """Calculate client status based on payments"""
    if not payments:
        # No payments - check how long since joining
        join_date = client['join_date']
        if isinstance(join_date, str):
            join_date = datetime.strptime(join_date, '%Y-%m-%d').date()
        
        months_since_join = (date.today().year - join_date.year) * 12 + (date.today().month - join_date.month)
        
        if months_since_join <= 1:
            return "due", None, 1
        else:
            return "inactive", None, months_since_join
    
    # Get latest payment
    latest_payment = max(payments, key=lambda x: (x['year'], x['month']))
    last_payment_month = f"{latest_payment['year']}-{latest_payment['month']:02d}"
    
    current_date = date.today()
    current_year = current_date.year
    current_month = current_date.month
    
    payment_year = latest_payment['year']
    payment_month = latest_payment['month']
    
    # Calculate months difference
    months_diff = (current_year - payment_year) * 12 + (current_month - payment_month)
    
    if months_diff == 0:
        return "active", last_payment_month, 0
    elif months_diff == 1:
        return "due", last_payment_month, 1
    else:
        return "inactive", last_payment_month, months_diff

# API Routes
@api_router.get("/")
async def root():
    return {"message": "Gym Management System API"}

@api_router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard_stats():
    # Get all clients and payments
    clients = await db.clients.find().to_list(None)
    payments = await db.payments.find().to_list(None)
    
    # Calculate stats
    total_clients = len(clients)
    active_count = 0
    due_count = 0
    inactive_count = 0
    
    for client in clients:
        client_payments = [p for p in payments if p['client_id'] == client['id']]
        status, _, _ = get_client_status(client, client_payments)
        
        if status == "active":
            active_count += 1
        elif status == "due":
            due_count += 1
        else:
            inactive_count += 1
    
    # Calculate revenue
    current_date = date.today()
    monthly_revenue = sum(p['amount_paid'] for p in payments 
                         if p['year'] == current_date.year and p['month'] == current_date.month)
    total_revenue = sum(p['amount_paid'] for p in payments)
    
    return DashboardStats(
        total_clients=total_clients,
        active_clients=active_count,
        due_clients=due_count,
        inactive_clients=inactive_count,
        monthly_revenue=monthly_revenue,
        total_revenue=total_revenue
    )

@api_router.post("/clients", response_model=Client)
async def create_client(client_data: ClientCreate):
    client_dict = client_data.dict()
    client_obj = Client(**client_dict)
    
    # Check if phone already exists
    existing_client = await db.clients.find_one({"phone": client_obj.phone})
    if existing_client:
        raise HTTPException(status_code=400, detail="Phone number already exists")
    
    # Convert date to string for MongoDB
    client_dict = client_obj.dict()
    client_dict['join_date'] = client_dict['join_date'].isoformat()
    client_dict['created_at'] = client_dict['created_at'].isoformat()
    
    await db.clients.insert_one(client_dict)
    return client_obj

@api_router.get("/clients", response_model=List[ClientWithStatus])
async def get_clients(status: str = "all", search: str = ""):
    # Get all clients and payments
    clients = await db.clients.find().to_list(None)
    payments = await db.payments.find().to_list(None)
    
    clients_with_status = []
    
    for client in clients:
        # Convert date strings back to date objects
        if isinstance(client['join_date'], str):
            client['join_date'] = datetime.strptime(client['join_date'], '%Y-%m-%d').date()
        if isinstance(client['created_at'], str):
            client['created_at'] = datetime.fromisoformat(client['created_at'].replace('Z', '+00:00'))
        
        # Filter by search term
        if search and search.lower() not in client['full_name'].lower() and search not in client['phone']:
            continue
        
        # Get payments for this client
        client_payments = [p for p in payments if p['client_id'] == client['id']]
        client_status, last_payment_month, months_due = get_client_status(client, client_payments)
        
        # Filter by status
        if status != "all" and client_status != status:
            continue
        
        clients_with_status.append(ClientWithStatus(
            **client,
            status=client_status,
            last_payment_month=last_payment_month,
            months_due=months_due
        ))
    
    # Sort by name
    clients_with_status.sort(key=lambda x: x.full_name.lower())
    return clients_with_status

@api_router.get("/clients/{client_id}", response_model=ClientWithStatus)
async def get_client(client_id: str):
    client = await db.clients.find_one({"id": client_id})
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    
    # Convert date strings back to date objects
    if isinstance(client['join_date'], str):
        client['join_date'] = datetime.strptime(client['join_date'], '%Y-%m-%d').date()
    if isinstance(client['created_at'], str):
        client['created_at'] = datetime.fromisoformat(client['created_at'].replace('Z', '+00:00'))
    
    # Get payments for this client
    payments = await db.payments.find({"client_id": client_id}).to_list(None)
    client_status, last_payment_month, months_due = get_client_status(client, payments)
    
    return ClientWithStatus(
        **client,
        status=client_status,
        last_payment_month=last_payment_month,
        months_due=months_due
    )

@api_router.put("/clients/{client_id}", response_model=Client)
async def update_client(client_id: str, client_data: ClientUpdate):
    client = await db.clients.find_one({"id": client_id})
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    
    update_data = {k: v for k, v in client_data.dict().items() if v is not None}
    
    if update_data:
        await db.clients.update_one({"id": client_id}, {"$set": update_data})
    
    updated_client = await db.clients.find_one({"id": client_id})
    
    # Convert date strings back to date objects
    if isinstance(updated_client['join_date'], str):
        updated_client['join_date'] = datetime.strptime(updated_client['join_date'], '%Y-%m-%d').date()
    if isinstance(updated_client['created_at'], str):
        updated_client['created_at'] = datetime.fromisoformat(updated_client['created_at'].replace('Z', '+00:00'))
    
    return Client(**updated_client)

@api_router.delete("/clients/{client_id}")
async def delete_client(client_id: str):
    client = await db.clients.find_one({"id": client_id})
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    
    # Delete client and all their payments
    await db.clients.delete_one({"id": client_id})
    await db.payments.delete_many({"client_id": client_id})
    
    return {"message": "Client deleted successfully"}

@api_router.post("/payments", response_model=Payment)
async def create_payment(payment_data: PaymentCreate):
    # Check if client exists
    client = await db.clients.find_one({"id": payment_data.client_id})
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    
    # Check if payment already exists for this month/year
    existing_payment = await db.payments.find_one({
        "client_id": payment_data.client_id,
        "year": payment_data.year,
        "month": payment_data.month
    })
    if existing_payment:
        raise HTTPException(status_code=400, detail="Payment already exists for this month")
    
    payment_obj = Payment(**payment_data.dict())
    
    # Convert date to string for MongoDB
    payment_dict = payment_obj.dict()
    payment_dict['payment_date'] = payment_dict['payment_date'].isoformat()
    payment_dict['created_at'] = payment_dict['created_at'].isoformat()
    
    await db.payments.insert_one(payment_dict)
    return payment_obj

@api_router.get("/payments", response_model=List[Payment])
async def get_payments(client_id: str = None):
    query = {}
    if client_id:
        query["client_id"] = client_id
    
    payments = await db.payments.find(query).to_list(None)
    
    # Convert date strings back to date objects
    for payment in payments:
        if isinstance(payment['payment_date'], str):
            payment['payment_date'] = datetime.strptime(payment['payment_date'], '%Y-%m-%d').date()
        if isinstance(payment['created_at'], str):
            payment['created_at'] = datetime.fromisoformat(payment['created_at'].replace('Z', '+00:00'))
    
    return [Payment(**payment) for payment in sorted(payments, key=lambda x: (x['year'], x['month']), reverse=True)]

@api_router.get("/payments/{client_id}/history")
async def get_client_payment_history(client_id: str):
    client = await db.clients.find_one({"id": client_id})
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    
    payments = await db.payments.find({"client_id": client_id}).to_list(None)
    
    # Convert date strings and add client info
    payment_history = []
    for payment in payments:
        if isinstance(payment['payment_date'], str):
            payment['payment_date'] = datetime.strptime(payment['payment_date'], '%Y-%m-%d').date()
        if isinstance(payment['created_at'], str):
            payment['created_at'] = datetime.fromisoformat(payment['created_at'].replace('Z', '+00:00'))
        
        # Convert date objects to strings for JSON serialization
        payment_history.append({
            "id": payment['id'],
            "client_id": payment['client_id'],
            "year": payment['year'],
            "month": payment['month'],
            "amount_paid": payment['amount_paid'],
            "payment_date": payment['payment_date'].isoformat() if hasattr(payment['payment_date'], 'isoformat') else payment['payment_date'],
            "created_at": payment['created_at'].isoformat() if hasattr(payment['created_at'], 'isoformat') else payment['created_at'],
            "client_name": client['full_name'],
            "month_year": f"{payment['month']:02d}/{payment['year']}"
        })
    
    return sorted(payment_history, key=lambda x: (x['year'], x['month']), reverse=True)

@api_router.delete("/payments/{payment_id}")
async def delete_payment(payment_id: str):
    payment = await db.payments.find_one({"id": payment_id})
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    await db.payments.delete_one({"id": payment_id})
    return {"message": "Payment deleted successfully"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()

