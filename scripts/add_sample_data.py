#!/usr/bin/env python3
"""
Add sample data to the gym management system
"""
import asyncio
import sys
import os
sys.path.append('/app/backend')

from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, date
import uuid

# MongoDB connection
MONGO_URL = "mongodb://localhost:27017"
DB_NAME = "test_database"

async def add_sample_data():
    print("🏋️  Adding sample data to Gym Management System...")
    
    mongo_client = AsyncIOMotorClient(MONGO_URL)
    db = mongo_client[DB_NAME]
    
    # Clear existing data
    await db.clients.delete_many({})
    await db.payments.delete_many({})
    print("✅ Cleared existing data")
    
    # Sample clients
    sample_clients = [
        {
            "id": str(uuid.uuid4()),
            "full_name": "Rajesh Kumar",
            "phone": "9876543210",
            "join_date": "2024-01-15",
            "monthly_fee": 2500.0,
            "created_at": datetime.utcnow().isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "full_name": "Priya Sharma",
            "phone": "9876543211",
            "join_date": "2024-02-01",
            "monthly_fee": 3000.0,
            "created_at": datetime.utcnow().isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "full_name": "Amit Singh",
            "phone": "9876543212",
            "join_date": "2024-03-10",
            "monthly_fee": 2000.0,
            "created_at": datetime.utcnow().isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "full_name": "Sunita Patel",
            "phone": "9876543213",
            "join_date": "2024-01-20",
            "monthly_fee": 2800.0,
            "created_at": datetime.utcnow().isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "full_name": "Vikram Yadav",
            "phone": "9876543214",
            "join_date": "2024-04-05",
            "monthly_fee": 3500.0,
            "created_at": datetime.utcnow().isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "full_name": "Neha Gupta",
            "phone": "9876543215",
            "join_date": "2024-02-15",
            "monthly_fee": 2200.0,
            "created_at": datetime.utcnow().isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "full_name": "Ravi Mehta",
            "phone": "9876543216",
            "join_date": "2024-01-05",
            "monthly_fee": 4000.0,
            "created_at": datetime.utcnow().isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "full_name": "Kavita Singh",
            "phone": "9876543217",
            "join_date": "2024-03-01",
            "monthly_fee": 2700.0,
            "created_at": datetime.utcnow().isoformat()
        }
    ]
    
    # Insert clients
    await db.clients.insert_many(sample_clients)
    print(f"✅ Added {len(sample_clients)} sample clients")
    
    # Sample payments (create some payment history)
    sample_payments = []
    current_date = date.today()
    current_year = current_date.year
    current_month = current_date.month
    
    for client in sample_clients:
        client_id = client["id"]
        monthly_fee = client["monthly_fee"]
        join_date = datetime.strptime(client["join_date"], "%Y-%m-%d").date()
        
        # Create payment history from join date to current
        start_year = join_date.year
        start_month = join_date.month
        
        year = start_year
        month = start_month
        
        while (year < current_year) or (year == current_year and month <= current_month):
            # Skip some payments to create different client statuses
            if client["full_name"] in ["Amit Singh", "Kavita Singh"] and month == current_month:
                # These clients will be "due" (missed current month)
                pass
            elif client["full_name"] in ["Vikram Yadav"] and month >= current_month - 1:
                # This client will be "inactive" (missed last 2 months)
                pass
            else:
                payment_id = str(uuid.uuid4())
                payment_date = date(year, month, min(15, 28))  # Payment on 15th of each month
                
                sample_payments.append({
                    "id": payment_id,
                    "client_id": client_id,
                    "year": year,
                    "month": month,
                    "amount_paid": monthly_fee,
                    "payment_date": payment_date.isoformat(),
                    "created_at": datetime.utcnow().isoformat()
                })
            
            # Move to next month
            month += 1
            if month > 12:
                month = 1
                year += 1
    
    if sample_payments:
        await db.payments.insert_many(sample_payments)
        print(f"✅ Added {len(sample_payments)} sample payments")
    
    # Print summary
    total_clients = await db.clients.count_documents({})
    total_payments = await db.payments.count_documents({})
    total_revenue = sum(p["amount_paid"] for p in sample_payments)
    
    print(f"\n📊 Database Summary:")
    print(f"   Total Clients: {total_clients}")
    print(f"   Total Payments: {total_payments}")
    print(f"   Total Revenue: ₹{total_revenue:,.2f}")
    print(f"\n🎉 Sample data added successfully!")
    print(f"🌐 Open your browser to: http://localhost:3000")
    
    mongo_client.close()

if __name__ == "__main__":
    asyncio.run(add_sample_data())