from fastapi import FastAPI, HTTPException, Depends, Request, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, Column, Integer, String, Float, select
from sqlalchemy.orm import sessionmaker, Session, DeclarativeBase
import logging
import time
import os

# ================= CONFIG =================
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./addresses.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

# ================= LOGGING =================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger("address-book")

# ================= FASTAPI =================
app = FastAPI(
    title="Address Book API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================= MIDDLEWARE =================
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()

    logger.info(f"Incoming: {request.method} {request.url.path}")

    response = await call_next(request)

    duration = time.time() - start
    logger.info(
        f"Completed: {request.method} {request.url.path} "
        f"| Status: {response.status_code} | {duration:.2f}s"
    )

    return response


# ================= DATABASE BASE =================
class Base(DeclarativeBase):
    pass


class AddressDB(Base):
    __tablename__ = "addresses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    street = Column(String, nullable=False)
    city = Column(String, nullable=False)
    country = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)


Base.metadata.create_all(bind=engine)


# ================= SCHEMAS =================
class Address(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    street: str = Field(min_length=3)
    city: str = Field(min_length=2)
    country: str = Field(min_length=2)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class AddressResponse(Address):
    id: int


# ================= DB DEPENDENCY =================
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ================= CREATE =================
@app.post("/addresses", response_model=AddressResponse, status_code=status.HTTP_201_CREATED)
def create_address(address: Address, db: Session = Depends(get_db)):

    logger.info(f"Creating address: {address.name}")

    existing = db.execute(
        select(AddressDB).where(AddressDB.name == address.name)
    ).scalar_one_or_none()

    if existing:
        logger.warning(f"Duplicate: {address.name}")
        raise HTTPException(status_code=400, detail="Address already exists")

    new_address = AddressDB(**address.model_dump())

    db.add(new_address)
    db.commit()
    db.refresh(new_address)

    logger.info(f"Created: {address.name}")

    return new_address


# ================= READ ALL =================
@app.get("/addresses", response_model=list[AddressResponse])
def list_addresses(db: Session = Depends(get_db)):

    logger.info("Fetching all addresses")

    result = db.execute(select(AddressDB)).scalars().all()

    logger.info(f"Total found: {len(result)}")

    return result


# ================= READ ONE =================
@app.get("/addresses/{address_id}", response_model=AddressResponse)
def get_address(address_id: int, db: Session = Depends(get_db)):

    logger.info(f"Fetching ID: {address_id}")

    address = db.get(AddressDB, address_id)

    if not address:
        logger.warning(f"Not found: {address_id}")
        raise HTTPException(status_code=404, detail="Address not found")

    return address


# ================= UPDATE =================
@app.put("/addresses/{address_id}", response_model=AddressResponse)
def update_address(address_id: int, address: Address, db: Session = Depends(get_db)):

    logger.info(f"Updating ID: {address_id}")

    db_address = db.get(AddressDB, address_id)

    if not db_address:
        raise HTTPException(status_code=404, detail="Address not found")

    conflict = db.execute(
        select(AddressDB).where(
            AddressDB.name == address.name,
            AddressDB.id != address_id
        )
    ).scalar_one_or_none()

    if conflict:
        raise HTTPException(status_code=400, detail="Name already exists")

    for key, value in address.model_dump().items():
        setattr(db_address, key, value)

    db.commit()
    db.refresh(db_address)

    logger.info(f"Updated ID: {address_id}")

    return db_address


# ================= DELETE =================
@app.delete("/addresses/{address_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_address(address_id: int, db: Session = Depends(get_db)):

    logger.info(f"Deleting ID: {address_id}")

    address = db.get(AddressDB, address_id)

    if not address:
        raise HTTPException(status_code=404, detail="Address not found")

    db.delete(address)
    db.commit()

    logger.info(f"Deleted ID: {address_id}")

    return None
