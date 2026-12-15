
from datetime import datetime, timedelta
from uuid import uuid4

from bicycle_rental_service_client import Client, AuthenticatedClient
from bicycle_rental_service_client.models.user_register import UserRegister
from bicycle_rental_service_client.models.body_authentication_login import BodyAuthenticationLogin
from bicycle_rental_service_client.models.customer_create import CustomerCreate
from bicycle_rental_service_client.models.rental_create import RentalCreate
from bicycle_rental_service_client.models.rental_update import RentalUpdate

from bicycle_rental_service_client.api.authentication import (
    authentication_register,
    authentication_login,
)
from bicycle_rental_service_client.api.customers import customers_create_customer
from bicycle_rental_service_client.api.bicycles import bicycles_list_bicycles
from bicycle_rental_service_client.api.rentals import (
    rentals_create_rental,
    rentals_update_rental,
)

BASE_URL = "http://localhost:8000"
API_HEADERS = {"x-api-key": "lab02-secret-key"}

# 1. Создаём тестовые данные
email = f"lab7-{uuid4().hex[:8]}@example.com"
password = f"Lab7-{uuid4().hex[:12]}!"

client = Client(base_url=BASE_URL, headers=API_HEADERS)

# 2. Регистрируем тестового пользователя
registered = authentication_register.sync(
    client=client,
    body=UserRegister(email=email, password=password),
)

if not registered or not hasattr(registered, "id"):
    raise RuntimeError(f"Registration failed: {registered}")

print("1. Test user registered:", email)

# 3. Авторизация
login = authentication_login.sync(
    client=client,
    body=BodyAuthenticationLogin(username=email, password=password),
)

if not login or not hasattr(login, "access_token"):
    raise RuntimeError(f"Login failed: {login}")

auth_client = AuthenticatedClient(
    base_url=BASE_URL,
    token=login.access_token,
    headers=API_HEADERS,
)

print("2. Login successful")

# 4. Создаём тестового клиента
customer = customers_create_customer.sync(
    client=auth_client,
    body=CustomerCreate(
        full_name="Lab Seven Test",
        email=f"customer-{uuid4().hex[:8]}@example.com",
        phone="+48123456789",
    ),
)

if not customer or not hasattr(customer, "id"):
    raise RuntimeError(f"Customer creation failed: {customer}")

print("3. Customer created:", customer.id)

# 5. Ищем доступный велосипед
bicycles = bicycles_list_bicycles.sync(
    client=auth_client,
    is_available=True,
    limit=20,
)

if not bicycles or not bicycles.items:
    raise RuntimeError("No available bicycles found")

bicycle_id = bicycles.items[0].id
print("4. Bicycle found:", bicycle_id)

# 6. Создаём аренду
start = datetime.now().replace(microsecond=0)
end = start + timedelta(days=1)

rental = rentals_create_rental.sync(
    client=auth_client,
    body=RentalCreate(
        bicycle_id=bicycle_id,
        customer_id=customer.id,
        start_date=start,
        end_date=end,
    ),
    idempotency_key=str(uuid4()),
)

if not rental or not hasattr(rental, "id"):
    raise RuntimeError(f"Rental creation failed: {rental}")

print("5. Rental created:", rental.id)

# 7. Обновляем аренду
updated = rentals_update_rental.sync(
    rental_id=rental.id,
    client=auth_client,
    body=RentalUpdate(end_date=end + timedelta(hours=1)),
)

if not updated or not hasattr(updated, "id"):
    raise RuntimeError(f"Rental update failed: {updated}")

print("6. Rental updated:", updated.id)
print("\nCONSUMER SCENARIO COMPLETED SUCCESSFULLY!")
