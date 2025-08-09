from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from .models import Shipment, User
from .schemas import ShipmentCreate, ShipmentUpdate, UserCreate, UserUpdate
from .auth import get_password_hash

async def get_shipment(db: AsyncSession, shipment_id: int):
    result = await db.execute(select(Shipment).where(Shipment.id == shipment_id))
    return result.scalar_one_or_none()

async def get_shipments(db: AsyncSession, skip: int = 0, limit: int = 10):
    result = await db.execute(select(Shipment).offset(skip).limit(limit))
    return result.scalars().all()

async def create_shipment(db: AsyncSession, shipment: ShipmentCreate):
    db_shipment = Shipment(**shipment.dict())
    db.add(db_shipment)
    await db.commit()
    await db.refresh(db_shipment)
    return db_shipment

async def update_shipment(db: AsyncSession, shipment_id: int, shipment: ShipmentUpdate):
    db_shipment = await get_shipment(db, shipment_id)
    if not db_shipment:
        return None
    for var, value in shipment.dict(exclude_unset=True).items():
        setattr(db_shipment, var, value)
    await db.commit()
    await db.refresh(db_shipment)
    return db_shipment

async def delete_shipment(db: AsyncSession, shipment_id: int):
    db_shipment = await get_shipment(db, shipment_id)
    if not db_shipment:
        return None
    await db.delete(db_shipment)
    await db.commit()
    return db_shipment

# User CRUD operations
async def get_user(db: AsyncSession, user_id: int):
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()

async def get_users(db: AsyncSession, skip: int = 0, limit: int = 10):
    result = await db.execute(select(User).offset(skip).limit(limit))
    return result.scalars().all()

async def get_user_by_email(db: AsyncSession, email: str):
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()

async def create_user(db: AsyncSession, user: UserCreate):
    # Hash the password before storing
    user_data = user.dict()
    user_data["password"] = get_password_hash(user_data["password"])
    db_user = User(**user_data)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

async def update_user(db: AsyncSession, user_id: int, user: UserUpdate):
    db_user = await get_user(db, user_id)
    if not db_user:
        return None
    
    update_data = user.dict(exclude_unset=True)
    
    # Hash password if it's being updated
    if "password" in update_data and update_data["password"]:
        update_data["password"] = get_password_hash(update_data["password"])
    
    for var, value in update_data.items():
        setattr(db_user, var, value)
    
    await db.commit()
    await db.refresh(db_user)
    return db_user

async def delete_user(db: AsyncSession, user_id: int):
    db_user = await get_user(db, user_id)
    if not db_user:
        return None
    await db.delete(db_user)
    await db.commit()
    return db_user