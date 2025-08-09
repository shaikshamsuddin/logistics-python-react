# 🔄 FastAPI + PostgreSQL Data Flow Explanation

## 📋 **Overview of the Complete System**

Your FastAPI application follows this flow:
```
HTTP Request → FastAPI → Pydantic Schema → CRUD Operations → SQLAlchemy → PostgreSQL
```

---

## 1. 🗄️ **Database Connection Setup**

### **File: `app/database.py`**

```python
# Step 1: Import required libraries
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Step 2: Define database connection string
DATABASE_URL = "postgresql+asyncpg://shamsuddin.shaik@localhost:5432/logistics_db"

# Step 3: Create async engine
engine = create_async_engine(DATABASE_URL, echo=True)

# Step 4: Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    class_=AsyncSession
)

# Step 5: Create base class for models
Base = declarative_base()
```

**What happens here:**
- **`create_async_engine`**: Creates a connection pool to PostgreSQL
- **`SessionLocal`**: Factory for creating database sessions
- **`Base`**: Base class that all your models will inherit from

---

## 2. 🏗️ **Schema Creation (Database Models)**

### **File: `app/models.py`**

```python
from sqlalchemy import Column, Integer, String, DateTime
from .database import Base
import datetime

class Shipment(Base):
    __tablename__ = "shipments"  # Table name in PostgreSQL
    
    # Column definitions
    id = Column(Integer, primary_key=True, index=True)
    origin = Column(String, nullable=False)
    destination = Column(String, nullable=False)
    status = Column(String, default="pending")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
```

**What happens here:**
- **`Base`**: Inherits from declarative_base() to make this a SQLAlchemy model
- **`__tablename__`**: Specifies the actual table name in PostgreSQL
- **`Column()`**: Defines each database column with its type and constraints

**Generated SQL (automatically):**
```sql
CREATE TABLE shipments (
    id SERIAL PRIMARY KEY,
    origin VARCHAR NOT NULL,
    destination VARCHAR NOT NULL,
    status VARCHAR DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 3. 📝 **API Schema Validation (Pydantic)**

### **File: `app/schemas.py`**

```python
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

# Base schema for common fields
class ShipmentBase(BaseModel):
    origin: str
    destination: str
    status: Optional[str] = "pending"

# Schema for creating new shipments
class ShipmentCreate(ShipmentBase):
    pass

# Schema for updating shipments
class ShipmentUpdate(BaseModel):
    origin: Optional[str]
    destination: Optional[str]
    status: Optional[str]

# Schema for API responses
class ShipmentOut(ShipmentBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True  # Allows conversion from SQLAlchemy model
```

**What happens here:**
- **`ShipmentCreate`**: Validates incoming data for creating shipments
- **`ShipmentUpdate`**: Validates data for updates (all fields optional)
- **`ShipmentOut`**: Defines the structure of API responses
- **`from_attributes = True`**: Enables conversion from SQLAlchemy models to Pydantic

---

## 4. 🔗 **API Endpoints (FastAPI Routes)**

### **File: `app/main.py`**

```python
@app.post("/shipments/", response_model=schemas.ShipmentOut)
async def create_shipment(shipment: schemas.ShipmentCreate, db: AsyncSession = Depends(deps.get_db)):
    return await crud.create_shipment(db, shipment)
```

**What happens here:**
1. **HTTP POST request** comes to `/shipments/`
2. **`schemas.ShipmentCreate`** validates the JSON request body
3. **`deps.get_db`** provides a database session
4. **`crud.create_shipment`** performs the database operation
5. **`response_model=schemas.ShipmentOut`** formats the response

---

## 5. 🛠️ **CRUD Operations**

### **File: `app/crud.py`**

```python
async def create_shipment(db: AsyncSession, shipment: schemas.ShipmentCreate):
    # Convert Pydantic schema to SQLAlchemy model
    db_shipment = models.Shipment(**shipment.dict())
    
    # Add to database session
    db.add(db_shipment)
    
    # Commit to database
    await db.commit()
    
    # Refresh to get generated ID
    await db.refresh(db_shipment)
    
    return db_shipment
```

**What happens here:**
1. **`shipment.dict()`**: Converts Pydantic model to dictionary
2. **`models.Shipment(**...)`**: Creates SQLAlchemy model instance
3. **`db.add()`**: Adds to session (not yet in database)
4. **`db.commit()`**: Actually saves to PostgreSQL
5. **`db.refresh()`**: Gets the generated ID from database

---

## 🔄 **Complete Flow Example: Creating a Shipment**

### **Step-by-Step Process:**

```
1. HTTP Request
   POST /shipments/
   {
     "origin": "New York",
     "destination": "Los Angeles",
     "status": "pending"
   }

2. FastAPI Route
   @app.post("/shipments/")
   → Validates with ShipmentCreate schema
   → Provides database session

3. Pydantic Validation
   ShipmentCreate validates:
   - origin: required string
   - destination: required string  
   - status: optional string (defaults to "pending")

4. CRUD Operation
   create_shipment() function:
   → Converts to SQLAlchemy model
   → Adds to database session
   → Commits to PostgreSQL

5. Database Insert
   INSERT INTO shipments (origin, destination, status, created_at)
   VALUES ('New York', 'Los Angeles', 'pending', NOW());

6. Response
   Returns ShipmentOut schema with:
   - All original data
   - Generated ID
   - Created timestamp
```

---

## 🗄️ **Database Session Management**

### **File: `app/deps.py`**

```python
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session
```

**What happens here:**
- **`SessionLocal()`**: Creates a new database session
- **`yield session`**: Provides session to the API endpoint
- **`async with`**: Automatically closes session when done

---

## 📊 **Visual Flow Diagram**

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   HTTP Client   │    │   FastAPI App   │    │   PostgreSQL    │
│                 │    │                 │    │                 │
│ POST /shipments │───▶│ 1. Route        │    │                 │
│ JSON Data       │    │ 2. Validation   │    │                 │
└─────────────────┘    │ 3. CRUD         │───▶│ 4. INSERT       │
                       │ 4. Response     │    │ 5. Return ID    │
                       └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   JSON Response │
                       │   with new ID   │
                       └─────────────────┘
```

---

## 🔧 **Key Components Summary**

| Component | Purpose | File |
|-----------|---------|------|
| **Database Connection** | Manages PostgreSQL connection pool | `database.py` |
| **Models** | Defines database table structure | `models.py` |
| **Schemas** | Validates API requests/responses | `schemas.py` |
| **CRUD** | Performs database operations | `crud.py` |
| **Dependencies** | Provides database sessions | `deps.py` |
| **Routes** | Defines API endpoints | `main.py` |

---

## 🚀 **Why This Architecture?**

1. **Separation of Concerns**: Each file has a specific responsibility
2. **Type Safety**: Pydantic ensures data validation
3. **Async Support**: Non-blocking database operations
4. **Scalability**: Easy to add new models and endpoints
5. **Maintainability**: Clear structure and dependencies

This architecture allows you to easily add new entities (like Vehicles, Drivers) by following the same pattern! 