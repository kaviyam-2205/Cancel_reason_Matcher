# Gamma POC — Cancel Reason Correction & Validation (Use Case 2)

A cancel reason correction system that matches misspelled or partial cancel reasons to canonical values using pure Python logic — no AI involved.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI |
| Matching Logic | Python difflib + Custom keyword scoring |
| Database | MySQL |
| Frontend | React.js |
| API Testing | Postman |

---

## Project Structure
reason_matcher/
├── app/
│   ├── api/
│   │   └── cancel.py        # Matching logic + API endpoint
│   ├── db/
│   │   └── connection.py    # MySQL connection
│   └── main.py              # FastAPI app entry point
├── frontend/                # React frontend
├── .env                     # DB credentials (not pushed)
├── requirements.txt
└── README.md

---

## Database Setup

Run this in MySQL Workbench:

```sql
CREATE TABLE main_reasons (
    id INTEGER AUTO_INCREMENT PRIMARY KEY,
    main_reason TEXT NOT NULL
);

CREATE TABLE sub_reasons (
    id INTEGER AUTO_INCREMENT PRIMARY KEY,
    main_reason_id INTEGER NOT NULL,
    sub_reason TEXT NOT NULL,
    FOREIGN KEY (main_reason_id) REFERENCES main_reasons(id)
);

CREATE TABLE cancel_corrections (
    id INTEGER AUTO_INCREMENT PRIMARY KEY,
    raw_main TEXT NOT NULL,
    raw_sub TEXT NOT NULL,
    matched_main TEXT,
    matched_sub TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

---

## Environment Setup

Create a `.env` file in the root folder:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=your_database_name
```

---

## How to Run

### Backend
```bash
# Activate virtual environment
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Start backend
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm start
```

### Access
Frontend : http://localhost:3000
Backend  : http://localhost:8000
API Docs : http://localhost:8000/docs

---

## API Endpoint

**POST** `/api/cancel/correct`

Request:
```json
{
    "raw_main": "wrong it",
    "raw_sub": "wrong c"
}
```

Response — Match found:
```json
{
    "raw_main": "wrong it",
    "raw_sub": "wrong c",
    "matched_main": "Wrong item ordered",
    "matched_sub": "Wrong color selected"
}
```

Response — No match:
```json
{
    "raw_main": "xyz123",
    "raw_sub": "abc999",
    "matched_main": "xyz123",
    "matched_sub": "abc999",
    "note": "No match found. Returning exact raw input."
}
```

---

## Matching Logic

1. Load all canonical main reasons from DB
2. Run difflib match on raw main reason (cutoff 0.5)
3. If difflib fails — keyword scoring fallback
4. If main matched — run same logic on sub reason within matched group
5. If either fails — return exact raw input as-is
6. Save every correction to cancel_corrections table with timestamp

---

## Key Notes

- Zero AI used — pure Python difflib + keyword logic only
- Main reason always matched first before attempting sub reason
- Unmatched inputs always returned as-is — nothing silently changed
- Every correction logged to DB with timestamp for full audit trail