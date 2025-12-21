<h1 align="center"> 🚀 FastAPI Student CRUD API </h1>

A fully-fledged **CRUD (Create, Read, Update, Delete)** backend built with **FastAPI** and **SQLite**, designed to demonstrate clean API architecture, proper schema validation, and production-ready patterns using **SQLModel**.

This project is ideal for:

* Learning FastAPI fundamentals the *right* way
* Interview-ready backend demos
* A solid starter template for real-world APIs

---

## ✨ Features

* ⚡ FastAPI with automatic Swagger & ReDoc
* 🗄 SQLite database (zero setup, file-based)
* 🧠 SQLModel (Pydantic + SQLAlchemy hybrid)
* 🔁 Full CRUD support
* 📄 Proper request & response schemas
* 🧩 Modular, scalable project structure
* 🔍 Pagination support
* 🛡 Input validation & error handling

---

## 📂 Project Structure

```
app/
├── main.py              # FastAPI app entry point
├── database.py          # DB engine & session management
├── models.py            # SQLModel database models
├── schemas.py           # Pydantic request/response schemas
└── routers/
    └── students.py      # Student CRUD endpoints

requirements.txt
README.md
```

---

## 🧱 Tech Stack

* **FastAPI** – High-performance Python web framework
* **SQLModel** – ORM + data validation
* **SQLite** – Lightweight embedded database
* **Uvicorn** – ASGI server

---

## ⚙️ Setup & Installation

### 1️⃣ Clone the repository

```bash
git clone <your-repo-url>
cd <repo-name>
```

### 2️⃣ Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate        # macOS/Linux
.venv\Scripts\activate           # Windows
```

### 3️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

---

## ▶️ Running the Application

```bash
uvicorn app.main:app --reload
```

The API will be available at:

* **API Base URL:** `http://127.0.0.1:8000`
* **Swagger UI:** `http://127.0.0.1:8000/docs`
* **ReDoc:** `http://127.0.0.1:8000/redoc`

The SQLite database file (`student_DB.db`) is created automatically on startup.

---

## 📌 API Endpoints

### Create a student

`POST /students/`

```json
{
  "name": "Alice",
  "age": 22,
  "course": "Computer Science"
}
```

---

### List students (with pagination)

`GET /students/?skip=0&limit=10`

---

### Get a student by ID

`GET /students/{id}`

---

### Replace a student (full update)

`PUT /students/{id}`

```json
{
  "name": "Alice",
  "age": 23,
  "course": "Data Science"
}
```

---

### Update a student (partial update)

`PATCH /students/{id}`

```json
{
  "course": "AI & ML"
}
```

---

### Delete a student

`DELETE /students/{id}`

---

## 🧠 Design Philosophy

* **Clear separation of concerns**
* **Explicit schemas** for safety and clarity
* **Dependency injection** for DB sessions
* **RESTful conventions** and proper HTTP status codes
* Designed to scale cleanly into:

  * Authentication
  * Role-based access
  * Async DB backends
  * Microservices

---

## 🔮 Possible Enhancements

* 🔐 JWT authentication
* 🧪 Unit & integration tests (pytest)
* 🐳 Docker & Docker Compose
* 📊 Admin dashboard / frontend
* 🗃 Migration support (Alembic)

---

## 📝 License

This project is open-source and free to use for learning, demos, and production experiments.

---

## ⭐ Final Note

This repo is intentionally **simple, clean, and extensible**.
No magic. No hidden complexity. Just solid backend engineering.

If you build on top of this, you’re building on a strong foundation.

Happy shipping 🚢

<div align="center">

![Developer](https://img.shields.io/badge/Developed%20By-Avijit_Jana-blueviolet?style=for-the-badge)

</div>

