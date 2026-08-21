# ShopSphere API

A production-style E-Commerce Backend API built with **FastAPI, PostgreSQL, SQLAlchemy, JWT Authentication, Docker, Redis and Pytest**.

ShopSphere is an E-Commerce backend project that implements the major backend operations required for an online shopping platform. The current implementation includes authentication, users, categories, products, inventory, shopping cart, wishlist, coupons, orders, notifications and product reviews.

The project is structured in a modular way with separate API routes, SQLAlchemy models, Pydantic schemas, security utilities, configuration and automated tests.

---

## Tech Stack

- **Python** – Main programming language
- **FastAPI** – REST API framework
- **PostgreSQL** – Relational database
- **SQLAlchemy** – ORM and database interaction
- **Pydantic** – Request and response validation
- **JWT** – Authentication
- **python-jose** – JWT implementation
- **Passlib / bcrypt** – Password hashing
- **Docker** – Containerization
- **Docker Compose** – Local infrastructure
- **Redis** – In-memory infrastructure
- **Pytest** – Automated testing
- **FastAPI TestClient** – API testing
- **pytest-cov** – Test coverage
- **Git** – Version control
- **GitHub** – Repository hosting
- **GitHub Actions** – CI
- **Kubernetes** – Deployment/scaling architecture

---

# Project Structure

```text
shopsphere-backend/
│
├── api/
│   ├── auth/
│   ├── cart/
│   ├── categories/
│   ├── coupons/
│   ├── inventory/
│   ├── notifications/
│   ├── orders/
│   ├── products/
│   ├── reviews/
│   └── wishlist/
│
├── core/
│   ├── config.py
│   └── security.py
│
├── models/
├── schemas/
│
├── tests/
│   ├── api/
│   └── integration/
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── pytest.ini
└── README.md