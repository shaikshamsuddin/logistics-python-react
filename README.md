# 🚚 FastAPI Logistics Application

A complete CRUD API for logistics management built with FastAPI, SQLAlchemy, and PostgreSQL.

## 🚀 Features

- **FastAPI** - Modern, fast web framework
- **PostgreSQL** - Robust relational database
- **SQLAlchemy** - SQL toolkit and ORM
- **Async/Await** - High-performance async operations
- **Automatic API Documentation** - Swagger UI included

## 📋 Prerequisites

- Python 3.9+
- PostgreSQL 15+
- pip

## 🛠️ Installation

1. **Clone and setup virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Start PostgreSQL:**
   ```bash
   brew services start postgresql@15
   ```

3. **Create database:**
   ```bash
   /opt/homebrew/opt/postgresql@15/bin/createdb logistics_db
   ```

4. **Run the application:**
   ```bash
   source venv/bin/activate
   uvicorn app.main:app --reload
   ```

## 🌐 API Endpoints

### Base URL: `http://127.0.0.1:8000`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Welcome message |
| GET | `/docs` | Interactive API documentation |
| GET | `/shipments/` | List all shipments |
| POST | `/shipments/` | Create new shipment |
| GET | `/shipments/{id}` | Get specific shipment |
| PUT | `/shipments/{id}` | Update shipment |
| DELETE | `/shipments/{id}` | Delete shipment |

## 📊 Database Schema

### Shipments Table
```sql
CREATE TABLE shipments (
    id SERIAL PRIMARY KEY,
    origin VARCHAR NOT NULL,
    destination VARCHAR NOT NULL,
    status VARCHAR DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 🔧 Configuration

### Database Connection
- **Host:** localhost
- **Port:** 5432
- **Database:** logistics_db
- **Username:** shamsuddin.shaik
- **Password:** (none - local authentication)

### Environment Variables
You can override the database URL using:
```bash
export DATABASE_URL="postgresql+asyncpg://username:password@host:port/database"
```

## 📝 Sample Data

The application comes with 4 sample shipments:
1. New York → Los Angeles (in_transit)
2. Chicago → Miami (pending)
3. Seattle → Boston (delivered)
4. Denver → Phoenix (pending)

## 🧪 Testing the API

### Using curl:

1. **Get all shipments:**
   ```bash
   curl http://127.0.0.1:8000/shipments/
   ```

2. **Create new shipment:**
   ```bash
   curl -X POST "http://127.0.0.1:8000/shipments/" \
        -H "Content-Type: application/json" \
        -d '{"origin": "San Francisco", "destination": "Austin", "status": "pending"}'
   ```

3. **Get specific shipment:**
   ```bash
   curl http://127.0.0.1:8000/shipments/1
   ```

4. **Update shipment:**
   ```bash
   curl -X PUT "http://127.0.0.1:8000/shipments/1" \
        -H "Content-Type: application/json" \
        -d '{"status": "delivered"}'
   ```

5. **Delete shipment:**
   ```bash
   curl -X DELETE http://127.0.0.1:8000/shipments/1
   ```

### Using Swagger UI:
Visit `http://127.0.0.1:8000/docs` for interactive API documentation.

## 🗄️ pgAdmin Connection

To connect pgAdmin to your database:

- **Host:** localhost
- **Port:** 5432
- **Database:** logistics_db
- **Username:** shamsuddin.shaik
- **Password:** (leave blank)

## 📁 Project Structure

```
pythonDemo/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI application
│   ├── database.py      # Database configuration
│   ├── models.py        # SQLAlchemy models
│   ├── schemas.py       # Pydantic schemas
│   ├── crud.py          # CRUD operations
│   └── deps.py          # Dependencies
├── venv/                # Virtual environment
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## 🚀 Next Steps

- Add authentication and authorization
- Implement more entities (Vehicles, Drivers, Customers)
- Add validation and error handling
- Create frontend application
- Add unit tests
- Deploy to production

## 📞 Support

For issues or questions, check the FastAPI documentation or PostgreSQL logs. 