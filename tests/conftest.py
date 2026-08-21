import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

import models
from app.main import app
from api.dependencies import get_db
from db.base import Base


TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg2://postgres:postgres@localhost:5433/shopsphere_test",
)

test_engine = create_engine(
    TEST_DATABASE_URL,
    pool_pre_ping=True,
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine,
)


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    Base.metadata.create_all(bind=test_engine)

    yield

    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(autouse=True)
def clean_test_database():
    with test_engine.begin() as connection:
        connection.execute(
            text(
                """
                TRUNCATE TABLE
                    notifications,
                    wishlist_items,
                    wishlists,
                    cart_items,
                    carts,
                    order_items,
                    orders,
                    coupons,
                    reviews,
                    inventory,
                    products,
                    categories,
                    users
                RESTART IDENTITY CASCADE
                """
            )
        )

    yield


@pytest.fixture()
def db_session():
    connection = test_engine.connect()
    session = TestingSessionLocal(bind=connection)

    try:
        yield session
    finally:
        session.close()
        connection.close()


@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
