# fastapi-address-book-api
FastAPI-based Address Book API with full CRUD operations, SQLAlchemy ORM, validation, and structured logging.

# Clone the repository
git clone https://github.com/AlfreadLeal/fastapi-address-book-api.git
cd fastapi-address-book-api

## Create virtual environment
# Windows:
python -m venv .venv
.venv\Scripts\activate

# Mac/Linux:
python3 -m venv .venv
source .venv/bin/activate

## Install dependencies
pip install fastapi pydantic sqlalchemy

# Or from requirements.txt
pip install -r requirements.txt


## Run FastAPI in terminal:

# For dev:
fastapi dev main.py

# For prod:
fastapi run main.py

# Open the Swagger
Swagger UI link: http://127.0.0.1:8000/docs


## API Endpoints for CRUD operation

# Create Address:
POST /addresses

# Get All Addresses
GET /addresses

# Get Address by ID
GET /addresses/{address_id}

# Update Address
PUT /addresses/{address_id}

# Delete Address
DELETE /addresses/{address_id}

# Example Request Body
{
  "name": "John Doe",
  "street": "123 Main Street",
  "city": "Manila",
  "country": "Philippines",
  "latitude": 14.5995,
  "longitude": 120.9842
}

# Author:
James Alfread Leal

