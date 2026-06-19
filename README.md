# Daun Penh Palace Boutique Hotel Management System

Django hotel management and booking system for **Daun Penh Palace Boutique**, Street 19z, Daun Penh, Phnom Penh, Cambodia.

## Features

- Public hotel website with room search, room listing, room details, reviews, amenities, and booking flow
- Guest registration, login, profile, booking history, and booking cancellation rules
- Custom dashboard at `/dashboard/` for bookings, rooms, guests, payments, housekeeping, maintenance, reports, staff, and settings
- Role-based access for Super Admin, Hotel Owner, Manager, Receptionist, Housekeeping, Accountant, and Guest
- Booking overlap protection, automatic nights/subtotal/tax/service-fee/total calculation, and booking code generation
- MySQL-ready environment configuration with optional SQLite switch for quick local preview
- Media upload support for hotel logo and room images
- Demo seed command for rooms, amenities, users, bookings, payments, reviews, and image records

## Requirements

- Python 3.12+
- MySQL 8.0.11+ or MariaDB 10.5+
- pip

## MySQL Setup

Current Django versions require MariaDB 10.5 or newer. Older XAMPP bundles such as MariaDB 10.4.x will not run this project on MySQL mode; upgrade XAMPP/MariaDB or use MySQL 8+.

Create the database:

```sql
CREATE DATABASE daun_penh_palace_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Create a MySQL user if needed:

```sql
CREATE USER 'daun_penh_user'@'localhost' IDENTIFIED BY 'your_mysql_password';
GRANT ALL PRIVILEGES ON daun_penh_palace_db.* TO 'daun_penh_user'@'localhost';
FLUSH PRIVILEGES;
```

## Configure Environment

Copy the example file:

```powershell
Copy-Item .env.example .env
```

Edit `.env`:

```env
SECRET_KEY=change-this-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
TIME_ZONE=Asia/Phnom_Penh
USE_SQLITE=False
DB_NAME=daun_penh_palace_db
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
```

For a quick local preview without MySQL, set:

```env
USE_SQLITE=True
```

## Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

## Database Migrations

```powershell
python manage.py migrate
```

## Create Superuser

```powershell
python manage.py createsuperuser
```

The app also includes role-based demo accounts via the seed command below.

## Seed Demo Data

```powershell
python manage.py seed_demo
```

This creates hotel settings, amenities, room types, rooms, room image records, demo users, sample bookings, a payment, and a review.

## Run Project

```powershell
python manage.py runserver
```

Open:

- Public site: `http://127.0.0.1:8000/`
- Dashboard: `http://127.0.0.1:8000/dashboard/`
- Django admin: `http://127.0.0.1:8000/admin/`

## Demo Accounts

| Role | Email | Password |
| --- | --- | --- |
| Super Admin | admin@daunpenhpalace.com | Admin12345 |
| Owner | owner@daunpenhpalace.com | Owner12345 |
| Manager | manager@daunpenhpalace.com | Manager12345 |
| Receptionist | reception@daunpenhpalace.com | Reception12345 |
| Housekeeping | housekeeping@daunpenhpalace.com | Housekeeping12345 |
| Accountant | accountant@daunpenhpalace.com | Accountant12345 |
| Guest | guest@example.com | Guest12345 |

## Managing Rooms and Bookings

- Add or edit rooms at `/dashboard/rooms/`
- Upload room images or use external placeholder image URLs from the room form
- Manage reservations at `/dashboard/bookings/`
- Confirm, cancel, check in, check out, or mark bookings paid from the booking detail page
- Record cash, bank transfer, ABA Pay, credit card, or other payments at `/dashboard/payments/`
- Update cleaning and maintenance status at `/dashboard/housekeeping/` and `/dashboard/maintenance/`

## QR Payment and Telegram Alerts

- Add the real bank/KHQR image or QR image URL in `/dashboard/settings/`
- Guests can pay from the booking confirmation page or `/my-bookings/`
- Submitted QR references are recorded as payments with `Submitted` status until staff verifies them
- Add `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` to `.env` to alert the bot for each new booking and payment submission

## Reports

Reports are available at `/dashboard/reports/` and include daily bookings, monthly revenue, occupancy rate, cancelled bookings, pending payments, room performance, and guest nationality summaries.

## Tests

```powershell
$env:USE_SQLITE='True'
python manage.py test
```
