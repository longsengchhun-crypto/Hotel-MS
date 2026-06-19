from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import Profile
from bookings.models import Booking, Review
from hotel.models import HotelSetting
from payments.models import Payment
from rooms.models import Amenity, Room, RoomImage, RoomType


DEMO_ACCOUNTS = [
    ("admin@daunpenhpalace.com", "Admin12345", Profile.SUPER_ADMIN, "System Admin"),
    ("owner@daunpenhpalace.com", "Owner12345", Profile.OWNER, "Hotel Owner"),
    ("manager@daunpenhpalace.com", "Manager12345", Profile.MANAGER, "Hotel Manager"),
    ("reception@daunpenhpalace.com", "Reception12345", Profile.RECEPTIONIST, "Front Desk Reception"),
    ("housekeeping@daunpenhpalace.com", "Housekeeping12345", Profile.HOUSEKEEPING, "Housekeeping Lead"),
    ("accountant@daunpenhpalace.com", "Accountant12345", Profile.ACCOUNTANT, "Hotel Accountant"),
    ("guest@example.com", "Guest12345", Profile.GUEST, "Demo Guest"),
]


class Command(BaseCommand):
    help = "Seed demo data for Daun Penh Palace Boutique."

    def handle(self, *args, **options):
        setting = HotelSetting.current()
        setting.hotel_name = "Daun Penh Palace Boutique"
        setting.address = "Street 19z, Daun Penh, Phnom Penh, Cambodia"
        setting.phone = "+855 23 456 789"
        setting.email = "reservations@daunpenhpalace.com"
        setting.description = (
            "Since 1998, Daun Penh Palace Boutique has been a classic boutique stay "
            "located just a minute from the Royal Palace and the National Museum."
        )
        setting.guest_rating = Decimal("8.5")
        setting.location_rating = Decimal("9.1")
        setting.tax_percentage = Decimal("10.00")
        setting.service_fee_percentage = Decimal("5.00")
        setting.payment_account_name = "Daun Penh Palace Boutique"
        setting.payment_account_number = "Add bank account in Dashboard Settings"
        setting.payment_instructions = "Scan the hotel QR, pay the exact booking total, then submit the bank reference number."
        setting.facebook_url = "https://www.facebook.com/DaunPenhPalace"
        setting.save()

        users = self._seed_users()
        amenities = self._seed_amenities()
        room_types = self._seed_room_types()
        rooms = self._seed_rooms(room_types, amenities)
        self._seed_bookings(users, rooms)

        self.stdout.write(self.style.SUCCESS("Demo data seeded."))

    def _seed_users(self):
        users = {}
        for email, password, role, full_name in DEMO_ACCOUNTS:
            user, created = User.objects.get_or_create(username=email, defaults={"email": email})
            if created:
                user.set_password(password)
            user.email = email
            user.is_staff = role != Profile.GUEST
            user.is_superuser = role == Profile.SUPER_ADMIN
            user.save()
            profile = user.profile
            profile.full_name = full_name
            profile.role = role
            profile.phone = "+855 12 000 000" if role != Profile.GUEST else "+855 12 345 111"
            profile.nationality = "Cambodian" if role != Profile.GUEST else "Singaporean"
            profile.save()
            users[email] = user
        return users

    def _seed_amenities(self):
        names = [
            "Free Wi-Fi",
            "Air conditioning",
            "Private bathroom",
            "Breakfast available",
            "City view",
            "Workspace",
            "Smart TV",
            "Mini fridge",
            "Airport transfer",
            "Daily housekeeping",
            "Rain shower",
            "Private balcony",
            "Kitchenette",
            "In-room safe",
            "Laundry service",
            "Bathtub",
        ]
        return {name: Amenity.objects.get_or_create(name=name)[0] for name in names}

    def _seed_room_types(self):
        data = [
            ("Deluxe Room", "Elegant boutique room for city stays.", Decimal("55.00")),
            ("Premier Balcony", "Larger room with balcony and warm city views.", Decimal("78.00")),
            ("Family Suite", "Spacious suite for families or longer Phnom Penh visits.", Decimal("105.00")),
            ("Executive Apartment", "Apartment-style stay with work and lounge space.", Decimal("135.00")),
            ("Heritage Twin", "Refined twin room for colleagues, friends, or flexible stays.", Decimal("68.00")),
            ("Royal Suite", "Top-floor suite with generous lounge space and premium comforts.", Decimal("185.00")),
        ]
        room_types = {}
        for name, description, price in data:
            room_type, _ = RoomType.objects.update_or_create(
                name=name,
                defaults={"description": description, "base_price": price},
            )
            room_types[name] = room_type
        return room_types

    def _seed_rooms(self, room_types, amenities):
        data = [
            {
                "room_number": "201",
                "name": "Deluxe King Room",
                "room_type": room_types["Deluxe Room"],
                "price_per_night": Decimal("55.00"),
                "max_guests": 2,
                "bed_type": "1 king bed",
                "room_size": "28 sqm",
                "amenities": ["Free Wi-Fi", "Air conditioning", "Private bathroom", "Smart TV", "Daily housekeeping"],
                "images": [
                    "https://images.unsplash.com/photo-1631049307264-da0ec9d70304?auto=format&fit=crop&w=1200&q=80",
                    "https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=1200&q=80",
                ],
            },
            {
                "room_number": "202",
                "name": "Deluxe Courtyard Room",
                "room_type": room_types["Deluxe Room"],
                "price_per_night": Decimal("58.00"),
                "max_guests": 2,
                "bed_type": "1 queen bed",
                "room_size": "30 sqm",
                "amenities": ["Free Wi-Fi", "Air conditioning", "Private bathroom", "Rain shower", "In-room safe"],
                "images": [
                    "https://images.unsplash.com/photo-1590490359683-658d3d23f972?auto=format&fit=crop&w=1200&q=80",
                    "https://images.unsplash.com/photo-1598928636135-d146006ff4be?auto=format&fit=crop&w=1200&q=80",
                ],
            },
            {
                "room_number": "203",
                "name": "Deluxe City Room",
                "room_type": room_types["Deluxe Room"],
                "price_per_night": Decimal("62.00"),
                "max_guests": 2,
                "bed_type": "1 king bed",
                "room_size": "31 sqm",
                "amenities": ["Free Wi-Fi", "Air conditioning", "Workspace", "Smart TV", "Daily housekeeping"],
                "images": [
                    "https://images.unsplash.com/photo-1566665797739-1674de7a421a?auto=format&fit=crop&w=1200&q=80",
                    "https://images.unsplash.com/photo-1560185007-cde436f6a4d0?auto=format&fit=crop&w=1200&q=80",
                ],
            },
            {
                "room_number": "204",
                "name": "Heritage Twin Room",
                "room_type": room_types["Heritage Twin"],
                "price_per_night": Decimal("68.00"),
                "max_guests": 2,
                "bed_type": "2 single beds",
                "room_size": "32 sqm",
                "amenities": ["Free Wi-Fi", "Air conditioning", "Private bathroom", "Workspace", "In-room safe"],
                "images": [
                    "https://images.unsplash.com/photo-1591088398332-8a7791972843?auto=format&fit=crop&w=1200&q=80",
                    "https://images.unsplash.com/photo-1584132915807-fd1f5fbc078f?auto=format&fit=crop&w=1200&q=80",
                ],
            },
            {
                "room_number": "305",
                "name": "Premier Balcony Room",
                "room_type": room_types["Premier Balcony"],
                "price_per_night": Decimal("78.00"),
                "max_guests": 2,
                "bed_type": "1 queen bed",
                "room_size": "34 sqm",
                "amenities": ["Free Wi-Fi", "Air conditioning", "City view", "Mini fridge", "Breakfast available"],
                "images": [
                    "https://images.unsplash.com/photo-1611892440504-42a792e24d32?auto=format&fit=crop&w=1200&q=80",
                    "https://images.unsplash.com/photo-1598928506311-c55ded91a20c?auto=format&fit=crop&w=1200&q=80",
                ],
            },
            {
                "room_number": "301",
                "name": "Premier Garden Balcony",
                "room_type": room_types["Premier Balcony"],
                "price_per_night": Decimal("82.00"),
                "max_guests": 2,
                "bed_type": "1 queen bed",
                "room_size": "36 sqm",
                "amenities": ["Free Wi-Fi", "Air conditioning", "Private balcony", "Mini fridge", "Breakfast available"],
                "images": [
                    "https://images.unsplash.com/photo-1594563703937-fdc640497dcd?auto=format&fit=crop&w=1200&q=80",
                    "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=1200&q=80",
                ],
            },
            {
                "room_number": "302",
                "name": "Premier Corner Balcony",
                "room_type": room_types["Premier Balcony"],
                "price_per_night": Decimal("88.00"),
                "max_guests": 2,
                "bed_type": "1 king bed",
                "room_size": "38 sqm",
                "amenities": ["Free Wi-Fi", "Air conditioning", "Private balcony", "City view", "In-room safe"],
                "images": [
                    "https://images.unsplash.com/photo-1578683010236-d716f9a3f461?auto=format&fit=crop&w=1200&q=80",
                    "https://images.unsplash.com/photo-1618221195710-dd6b41faaea6?auto=format&fit=crop&w=1200&q=80",
                ],
            },
            {
                "room_number": "306",
                "name": "Heritage Twin Balcony",
                "room_type": room_types["Heritage Twin"],
                "price_per_night": Decimal("74.00"),
                "max_guests": 2,
                "bed_type": "2 single beds",
                "room_size": "35 sqm",
                "amenities": ["Free Wi-Fi", "Air conditioning", "Private balcony", "Workspace", "Daily housekeeping"],
                "images": [
                    "https://images.unsplash.com/photo-1631049552057-403cdb8f0658?auto=format&fit=crop&w=1200&q=80",
                    "https://images.unsplash.com/photo-1595526114035-0d45ed16cfbf?auto=format&fit=crop&w=1200&q=80",
                ],
            },
            {
                "room_number": "402",
                "name": "Family Suite",
                "room_type": room_types["Family Suite"],
                "price_per_night": Decimal("105.00"),
                "max_guests": 4,
                "bed_type": "1 king bed and 2 single beds",
                "room_size": "52 sqm",
                "amenities": ["Free Wi-Fi", "Air conditioning", "Private bathroom", "Smart TV", "Mini fridge", "Daily housekeeping"],
                "images": [
                    "https://images.unsplash.com/photo-1595576508898-0ad5c879a061?auto=format&fit=crop&w=1200&q=80",
                    "https://images.unsplash.com/photo-1600566752355-35792bedcfea?auto=format&fit=crop&w=1200&q=80",
                ],
            },
            {
                "room_number": "401",
                "name": "Family Courtyard Suite",
                "room_type": room_types["Family Suite"],
                "price_per_night": Decimal("112.00"),
                "max_guests": 4,
                "bed_type": "1 king bed and 2 single beds",
                "room_size": "56 sqm",
                "amenities": ["Free Wi-Fi", "Air conditioning", "Private bathroom", "Bathtub", "Mini fridge", "Daily housekeeping"],
                "images": [
                    "https://images.unsplash.com/photo-1578991624414-276ef23a534f?auto=format&fit=crop&w=1200&q=80",
                    "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1200&q=80",
                ],
            },
            {
                "room_number": "403",
                "name": "Family Connecting Suite",
                "room_type": room_types["Family Suite"],
                "price_per_night": Decimal("118.00"),
                "max_guests": 5,
                "bed_type": "1 king bed and 3 single beds",
                "room_size": "62 sqm",
                "amenities": ["Free Wi-Fi", "Air conditioning", "Private bathroom", "Smart TV", "Mini fridge", "Laundry service"],
                "images": [
                    "https://images.unsplash.com/photo-1618773928121-c32242e63f39?auto=format&fit=crop&w=1200&q=80",
                    "https://images.unsplash.com/photo-1600607687920-4e2a09cf159d?auto=format&fit=crop&w=1200&q=80",
                ],
            },
            {
                "room_number": "404",
                "name": "Family Residence Suite",
                "room_type": room_types["Family Suite"],
                "price_per_night": Decimal("128.00"),
                "max_guests": 5,
                "bed_type": "2 queen beds and sofa bed",
                "room_size": "66 sqm",
                "amenities": ["Free Wi-Fi", "Air conditioning", "Kitchenette", "Smart TV", "Mini fridge", "Laundry service"],
                "images": [
                    "https://images.unsplash.com/photo-1611892440504-42a792e24d32?auto=format&fit=crop&w=1200&q=80",
                    "https://images.unsplash.com/photo-1615873968403-89e068629265?auto=format&fit=crop&w=1200&q=80",
                ],
            },
            {
                "room_number": "501",
                "name": "Executive Apartment",
                "room_type": room_types["Executive Apartment"],
                "price_per_night": Decimal("135.00"),
                "max_guests": 3,
                "bed_type": "1 king bed and sofa bed",
                "room_size": "68 sqm",
                "amenities": ["Free Wi-Fi", "Air conditioning", "Workspace", "City view", "Mini fridge", "Airport transfer"],
                "images": [
                    "https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?auto=format&fit=crop&w=1200&q=80",
                    "https://images.unsplash.com/photo-1560448075-bb485b067938?auto=format&fit=crop&w=1200&q=80",
                ],
            },
            {
                "room_number": "502",
                "name": "Executive Residence",
                "room_type": room_types["Executive Apartment"],
                "price_per_night": Decimal("148.00"),
                "max_guests": 3,
                "bed_type": "1 king bed and sofa bed",
                "room_size": "74 sqm",
                "amenities": ["Free Wi-Fi", "Air conditioning", "Workspace", "Kitchenette", "Laundry service", "Airport transfer"],
                "images": [
                    "https://images.unsplash.com/photo-1554995207-c18c203602cb?auto=format&fit=crop&w=1200&q=80",
                    "https://images.unsplash.com/photo-1560440021-33f9b867899d?auto=format&fit=crop&w=1200&q=80",
                ],
            },
            {
                "room_number": "503",
                "name": "Executive Long-Stay Apartment",
                "room_type": room_types["Executive Apartment"],
                "price_per_night": Decimal("158.00"),
                "max_guests": 4,
                "bed_type": "1 king bed and 2 single beds",
                "room_size": "82 sqm",
                "amenities": ["Free Wi-Fi", "Air conditioning", "Workspace", "Kitchenette", "Mini fridge", "Laundry service"],
                "images": [
                    "https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?auto=format&fit=crop&w=1200&q=80",
                    "https://images.unsplash.com/photo-1600566753190-17f0baa2a6c3?auto=format&fit=crop&w=1200&q=80",
                ],
            },
            {
                "room_number": "601",
                "name": "Royal Palace Suite",
                "room_type": room_types["Royal Suite"],
                "price_per_night": Decimal("185.00"),
                "max_guests": 3,
                "bed_type": "1 king bed and lounge sofa",
                "room_size": "92 sqm",
                "amenities": ["Free Wi-Fi", "Air conditioning", "City view", "Bathtub", "Private balcony", "Airport transfer"],
                "images": [
                    "https://images.unsplash.com/photo-1596394516093-501ba68a0ba6?auto=format&fit=crop&w=1200&q=80",
                    "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=1200&q=80",
                ],
            },
            {
                "room_number": "602",
                "name": "Royal Penthouse Suite",
                "room_type": room_types["Royal Suite"],
                "price_per_night": Decimal("220.00"),
                "max_guests": 4,
                "bed_type": "1 king bed and private lounge",
                "room_size": "110 sqm",
                "amenities": ["Free Wi-Fi", "Air conditioning", "City view", "Bathtub", "Private balcony", "Airport transfer"],
                "images": [
                    "https://images.unsplash.com/photo-1578683010236-d716f9a3f461?auto=format&fit=crop&w=1200&q=80",
                    "https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?auto=format&fit=crop&w=1200&q=80",
                ],
            },
        ]
        rooms = {}
        for item in data:
            room, _ = Room.objects.update_or_create(
                room_number=item["room_number"],
                defaults={
                    "name": item["name"],
                    "room_type": item["room_type"],
                    "description": (
                        f"{item['name']} at Daun Penh Palace Boutique with clean lines, warm finishes, "
                        "and practical comfort for Phnom Penh travelers."
                    ),
                    "price_per_night": item["price_per_night"],
                    "max_guests": item["max_guests"],
                    "bed_type": item["bed_type"],
                    "room_size": item["room_size"],
                    "status": Room.AVAILABLE,
                    "is_active": True,
                },
            )
            room.amenities.set([amenities[name] for name in item["amenities"]])
            for index, url in enumerate(item["images"]):
                RoomImage.objects.get_or_create(
                    room=room,
                    external_url=url,
                    defaults={"caption": item["name"], "is_primary": index == 0},
                )
            rooms[item["room_number"]] = room
        return rooms

    def _seed_bookings(self, users, rooms):
        if Booking.objects.exists():
            return

        guest = users["guest@example.com"]
        manager = users["manager@daunpenhpalace.com"]
        today = timezone.localdate()
        bookings = [
            {
                "room": rooms["201"],
                "check_in": today + timedelta(days=3),
                "check_out": today + timedelta(days=5),
                "number_of_guests": 2,
                "status": Booking.CONFIRMED,
            },
            {
                "room": rooms["305"],
                "check_in": today + timedelta(days=7),
                "check_out": today + timedelta(days=10),
                "number_of_guests": 2,
                "status": Booking.PENDING,
            },
        ]
        created_bookings = []
        for item in bookings:
            booking = Booking(
                guest=guest,
                room=item["room"],
                check_in=item["check_in"],
                check_out=item["check_out"],
                number_of_guests=item["number_of_guests"],
                status=item["status"],
                payment_status=Booking.UNPAID,
                special_request="Late arrival possible.",
                created_by=manager,
            )
            booking.full_clean()
            booking.save()
            created_bookings.append(booking)

        Payment.objects.create(
            booking=created_bookings[0],
            amount=created_bookings[0].total_amount,
            payment_method=Payment.ABA_PAY,
            payment_status=Payment.PAID,
            reference_number="ABA-DEMO-001",
            note="Demo ABA Pay placeholder.",
        )
        Review.objects.create(
            guest=guest,
            booking=created_bookings[0],
            rating=9,
            comment="Clean room, friendly staff, and an excellent Daun Penh location.",
        )
