from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from datetime import timedelta
from . import models, schemas, crud, deps, auth
from .database import engine

app = FastAPI(title="Logistics API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Logistics API"}

@app.post("/shipments/", response_model=schemas.ShipmentOut, status_code=status.HTTP_201_CREATED)
async def create_shipment(shipment: schemas.ShipmentCreate, db: AsyncSession = Depends(deps.get_db)):
    return await crud.create_shipment(db, shipment)

@app.get("/shipments/", response_model=List[schemas.ShipmentOut])
async def read_shipments(skip: int = 0, limit: int = 10, db: AsyncSession = Depends(deps.get_db)):
    return await crud.get_shipments(db, skip=skip, limit=limit)

@app.get("/shipments/{shipment_id}", response_model=schemas.ShipmentOut)
async def read_shipment(shipment_id: int, db: AsyncSession = Depends(deps.get_db)):
    shipment = await crud.get_shipment(db, shipment_id)
    if shipment is None:
        raise HTTPException(status_code=404, detail="Shipment not found")
    return shipment

@app.put("/shipments/{shipment_id}", response_model=schemas.ShipmentOut)
async def update_shipment(shipment_id: int, shipment: schemas.ShipmentUpdate, db: AsyncSession = Depends(deps.get_db)):
    updated = await crud.update_shipment(db, shipment_id, shipment)
    if updated is None:
        raise HTTPException(status_code=404, detail="Shipment not found")
    return updated

@app.delete("/shipments/{shipment_id}", response_model=schemas.ShipmentOut)
async def delete_shipment(shipment_id: int, db: AsyncSession = Depends(deps.get_db)):
    deleted = await crud.delete_shipment(db, shipment_id)
    if deleted is None:
        raise HTTPException(status_code=404, detail="Shipment not found")
    return deleted

# User endpoints
@app.post("/users/", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
async def create_user(user: schemas.UserCreate, db: AsyncSession = Depends(deps.get_db)):
    # Check if user with email already exists
    existing_user = await crud.get_user_by_email(db, user.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return await crud.create_user(db, user)

@app.get("/users/", response_model=List[schemas.UserOut])
async def read_users(
    skip: int = 0, 
    limit: int = 10, 
    db: AsyncSession = Depends(deps.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # Only admin can list all users
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough permissions")
    return await crud.get_users(db, skip=skip, limit=limit)

@app.get("/users/{user_id}", response_model=schemas.UserOut)
async def read_user(
    user_id: int, 
    db: AsyncSession = Depends(deps.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # Users can only see their own profile, admins can see any profile
    if current_user.id != user_id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    user = await crud.get_user(db, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.put("/users/{user_id}", response_model=schemas.UserOut)
async def update_user(
    user_id: int, 
    user: schemas.UserUpdate, 
    db: AsyncSession = Depends(deps.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # Users can only update their own profile, admins can update any profile
    if current_user.id != user_id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    updated = await crud.update_user(db, user_id, user)
    if updated is None:
        raise HTTPException(status_code=404, detail="User not found")
    return updated

@app.delete("/users/{user_id}", response_model=schemas.UserOut)
async def delete_user(
    user_id: int, 
    db: AsyncSession = Depends(deps.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # Only admins can delete users
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    deleted = await crud.delete_user(db, user_id)
    if deleted is None:
        raise HTTPException(status_code=404, detail="User not found")
    return deleted

# Authentication endpoints
@app.post("/auth/login", response_model=schemas.Token)
async def login(user_credentials: schemas.UserLogin, db: AsyncSession = Depends(deps.get_db)):
    user = await auth.authenticate_user(db, user_credentials.email, user_credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }

@app.post("/auth/register", response_model=schemas.Token)
async def register(user: schemas.UserCreate, db: AsyncSession = Depends(deps.get_db)):
    # Check if user with email already exists
    existing_user = await crud.get_user_by_email(db, user.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    db_user = await crud.create_user(db, user)
    
    # Generate token for the new user
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": db_user.email}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": db_user
    }

@app.get("/auth/me", response_model=schemas.UserOut)
async def get_current_user_info(
    credentials: HTTPBearer = Depends(auth.security),
    db: AsyncSession = Depends(deps.get_db)
):
    user = await auth.get_current_user(db, credentials)
    return user 