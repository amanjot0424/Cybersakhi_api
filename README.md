# CyberSakhi: Incident Management API Engine

A robust, enterprise-grade REST API backend built to securely ingest, validate, and manage citizen cybercrime incident logs. Built with high-speed performance, clean data boundaries, and role-based access controls.

## 🛠️ Tech Stack & Key Architectures
* **Core Framework:** FastAPI (Asynchronous Python framework)
* **Data Layer:** SQLAlchemy ORM with SQLite backend mapping
* **Security Layer:** Stateless JWT Bearer tokens and BCrypt salted password hashing
* **Data Validation Engine:** Pydantic v2 type enforcement

## 🧠 Strategic AI Engineering Foundations
This backend is built cleanly using a **Service-Oriented Architecture**. Core business rules—like tracking ID generation and priority metrics computation—are strictly isolated from the API routing layer inside `src/services/`. This architectural segregation ensures that when modern AI components (such as *Scam Classification Engines*, *Fake URL Detectors*, or *LLM Chat Assistant Hooks*) are added down the line, they can be plugged straight into the service core without altering a single endpoint path or database structure.

## 🚀 Architectural Layout
- **Multi-Tenant Data Security:** Strict endpoint query scopes guarantee that Citizens can only access, view, and track their own historical records.
- **Dynamic Query Pattern Filtering:** The Admin surveillance hub supports optimized multi-conditional filtering parameter bounds (by Status, Priority, Category) and case-insensitive keyword substring matching using `.ilike()` database execution patterns.
- **Stateless Authorization Guards:** Enforces strict Role-Based Access Control (RBAC) to intercept requests before executing computational tasks.

## 📦 Project Setup & Local Execution

1. Clone the repository and initialize a virtual environment:
   ```bash
   git clone [https://github.com/yourusername/cybersakhi-api.git](https://github.com/yourusername/cybersakhi-api.git)
   cd cybersakhi-api
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate