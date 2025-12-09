from django.utils import timezone
from datetime import timedelta


class DataPopulator:
    """Main class to populate all initial data for the border crossing system"""

    def __init__(self):
        self.stats = {
            'countries': {'created': 0, 'updated': 0, 'failed': 0},
            'cities': {'created': 0, 'updated': 0, 'failed': 0},
            'border_regions': {'created': 0, 'updated': 0, 'failed': 0},
            'checkpoint_types': {'created': 0, 'updated': 0, 'failed': 0},
            'border_checkpoints': {'created': 0, 'updated': 0, 'failed': 0},
            'transport_categories': {'created': 0, 'updated': 0, 'failed': 0},
            'airplane_types': {'created': 0, 'updated': 0, 'failed': 0},
            'flight_plans': {'created': 0, 'updated': 0, 'failed': 0},
            'train_schedules': {'created': 0, 'updated': 0, 'failed': 0},
            'vehicle_schedules': {'created': 0, 'updated': 0, 'failed': 0},
            'genders': {'created': 0, 'updated': 0, 'failed': 0},
            'document_types': {'created': 0, 'updated': 0, 'failed': 0},
            'stay_durations': {'created': 0, 'updated': 0, 'failed': 0},
            'violation_types': {'created': 0, 'updated': 0, 'failed': 0},
            'visa_types': {'created': 0, 'updated': 0, 'failed': 0},
            'travel_purposes': {'created': 0, 'updated': 0, 'failed': 0},
            'applications': {'created': 0, 'updated': 0, 'failed': 0},
            'programs': {'created': 0, 'updated': 0, 'failed': 0},
            'permissions': {'created': 0, 'updated': 0, 'failed': 0},
            'roles': {'created': 0, 'updated': 0, 'failed': 0},
        }

        # Cache for created objects
        self.cache = {
            'countries': {},
            'cities': {},
            'border_regions': {},
            'checkpoint_types': {},
            'transport_categories': {},
            'airplane_types': {},
        }

    def safe_create_or_update(self, model_name, func):
        """Wrapper to safely execute create/update functions"""
        try:
            func()
            print(f"✅ {model_name} completed successfully")
        except Exception as e:
            print(f"❌ Error in {model_name}: {str(e)}")
            import traceback
            traceback.print_exc()

    def set_translation(self, obj, language, field, value):
        """Helper to safely set translations"""
        try:
            obj.set_current_language(language)
            setattr(obj, field, value)
            obj.save()
        except Exception as e:
            print(f"  ⚠️  Translation error ({language}): {str(e)}")

    def populate_countries(self):
        """Populate countries"""
        from apps.locations.models import Country

        countries = [
            {"code": "UZB", "uz": "O'zbekiston", "ru": "Узбекистан"},
            {"code": "RUS", "uz": "Rossiya", "ru": "Россия"},
            {"code": "KAZ", "uz": "Qozog'iston", "ru": "Казахстан"},
            {"code": "TJK", "uz": "Tojikiston", "ru": "Таджикистан"},
            {"code": "TKM", "uz": "Turkmaniston", "ru": "Туркменистан"},
            {"code": "AFG", "uz": "Afg'oniston", "ru": "Афганистан"},
            {"code": "KGZ", "uz": "Qirg'iziston", "ru": "Киргизия"},
            {"code": "TUR", "uz": "Turkiya", "ru": "Турция"},
            {"code": "DEU", "uz": "Germaniya", "ru": "Германия"},
        ]

        for c in countries:
            try:
                obj, created = Country.objects.get_or_create(code=c["code"])
                self.set_translation(obj, "uz", "name", c["uz"])
                self.set_translation(obj, "ru", "name", c["ru"])

                self.cache['countries'][c["code"]] = obj

                if created:
                    self.stats['countries']['created'] += 1
                    print(f"  ✓ Created: {c['code']} - {c['ru']}")
                else:
                    self.stats['countries']['updated'] += 1
                    print(f"  ✓ Updated: {c['code']} - {c['ru']}")
            except Exception as e:
                self.stats['countries']['failed'] += 1
                print(f"  ✗ Failed: {c['code']} - {str(e)}")

    def populate_cities(self):
        """Populate cities"""
        from apps.locations.models import City

        cities = [
            {"country": "UZB", "uz": "Toshkent", "ru": "Ташкент"},
            {"country": "UZB", "uz": "Samarqand", "ru": "Самарканд"},
            {"country": "RUS", "uz": "Moskva", "ru": "Москва"},
            {"country": "RUS", "uz": "Qozon", "ru": "Казань"},
            {"country": "RUS", "uz": "Sankt-Peterburg", "ru": "Санкт-Петербург"},
            {"country": "KAZ", "uz": "Olmaota", "ru": "Алматы"},
            {"country": "TUR", "uz": "Istanbul", "ru": "Стамбул"},
            {"country": "KAZ", "uz": "Nur-Sultan", "ru": "Нур-Султан"},
            {"country": "KAZ", "uz": "Astana", "ru": "Астана"},
        ]

        for city_data in cities:
            try:
                country = self.cache['countries'].get(city_data["country"])
                if not country:
                    print(f"  ⚠️  Country {city_data['country']} not found, skipping city {city_data['uz']}")
                    continue

                # Check if city already exists
                existing = City.objects.filter(
                    country=country,
                    translations__name=city_data["uz"]
                ).first()

                if existing:
                    obj = existing
                    created = False
                else:
                    obj = City.objects.create(country=country)
                    created = True

                self.set_translation(obj, "uz", "name", city_data["uz"])
                self.set_translation(obj, "ru", "name", city_data["ru"])

                self.cache['cities'][city_data["uz"]] = obj

                if created:
                    self.stats['cities']['created'] += 1
                    print(f"  ✓ Created: {city_data['uz']} - {city_data['ru']}")
                else:
                    self.stats['cities']['updated'] += 1
                    print(f"  ✓ Updated: {city_data['uz']} - {city_data['ru']}")
            except Exception as e:
                self.stats['cities']['failed'] += 1
                print(f"  ✗ Failed: {city_data['uz']} - {str(e)}")

    def populate_border_regions(self):
        """Populate border regions"""
        from apps.checkpoints.models import BorderRegion

        regions = [
            {"code": "TASH", "uz": "Toshkent viloyati", "ru": "Ташкентская область"},
            {"code": "SURD", "uz": "Surxondaryo", "ru": "Сурхандарьинская"},
            {"code": "SIRD", "uz": "Sirdaryo", "ru": "Сырдарьинская"},
            {"code": "XORA", "uz": "Xorazm", "ru": "Хорезмская"},
            {"code": "FARG", "uz": "Farg'ona", "ru": "Ферганская"},
        ]

        uzb = self.cache['countries'].get("UZB")
        if not uzb:
            print("  ⚠️  Uzbekistan country not found, skipping border regions")
            return

        for region_data in regions:
            try:
                obj, created = BorderRegion.objects.get_or_create(
                    code=region_data["code"],
                    defaults={"country": uzb, "is_active": True}
                )

                if not created:
                    obj.country = uzb
                    obj.is_active = True
                    obj.save()

                self.set_translation(obj, "uz", "name", region_data["uz"])
                self.set_translation(obj, "ru", "name", region_data["ru"])

                self.cache['border_regions'][region_data["uz"]] = obj

                if created:
                    self.stats['border_regions']['created'] += 1
                    print(f"  ✓ Created: {region_data['code']} - {region_data['ru']}")
                else:
                    self.stats['border_regions']['updated'] += 1
                    print(f"  ✓ Updated: {region_data['code']} - {region_data['ru']}")
            except Exception as e:
                self.stats['border_regions']['failed'] += 1
                print(f"  ✗ Failed: {region_data['code']} - {str(e)}")

    def populate_checkpoint_types(self):
        """Populate checkpoint types"""
        from apps.checkpoints.models import CheckPointType
        from core.utils.constants import CheckPointTypes

        checkpoint_types = [
            {'code': CheckPointTypes.AIR, 'uz': 'Aviatsiya', 'ru': 'Авиационный'},
            {'code': CheckPointTypes.JD, 'uz': "Temiryo'l", 'ru': 'Железнодорожный'},
            {'code': CheckPointTypes.RIV, 'uz': 'Daryo', 'ru': 'Речной'},
            {'code': CheckPointTypes.AVT, 'uz': "Avtoyo'l", 'ru': 'Автодорожный'},
        ]

        for cp_data in checkpoint_types:
            try:
                obj, created = CheckPointType.objects.get_or_create(code=cp_data['code'])

                self.set_translation(obj, "uz", "name", cp_data["uz"])
                self.set_translation(obj, "ru", "name", cp_data["ru"])

                self.cache['checkpoint_types'][cp_data['code']] = obj

                if created:
                    self.stats['checkpoint_types']['created'] += 1
                    print(f"  ✓ Created: {cp_data['code']} - {cp_data['ru']}")
                else:
                    self.stats['checkpoint_types']['updated'] += 1
                    print(f"  ✓ Updated: {cp_data['code']} - {cp_data['ru']}")
            except Exception as e:
                self.stats['checkpoint_types']['failed'] += 1
                print(f"  ✗ Failed: {cp_data['code']} - {str(e)}")

    def populate_border_checkpoints(self):
        """Populate border checkpoints"""
        from apps.checkpoints.models import BorderCheckPoint
        from core.utils.constants import CheckPointTypes, BorderCheckPointStatus

        checkpoints = [
            {
                "name": "G'ishtkuprik",
                "code": "GCP",
                "base": "G'ishtkuprik chegara punkti",
                "secondary": "Гишткўприк КПП",
                "region": "Toshkent viloyati",
                "dest": "KAZ",
                "allowed": "UZB",
                "type": CheckPointTypes.AVT,
            },
            {
                "name": "Oybek",
                "code": "OYB",
                "base": "Oybek chegara punkti",
                "secondary": "Ойбек КПП",
                "region": "Surxondaryo",
                "dest": "TJK",
                "allowed": "UZB",
                "type": CheckPointTypes.AVT,
            },
            {
                "name": "Farap",
                "code": "FRP",
                "base": "Farap chegara punkti",
                "secondary": "Фарап КПП",
                "region": "Xorazm",
                "dest": "TKM",
                "allowed": "UZB",
                "type": CheckPointTypes.AVT,
            },
            {
                "name": "Termez",
                "code": "TRM",
                "base": "Termez chegara punkti",
                "secondary": "Термез КПП",
                "region": "Surxondaryo",
                "dest": "AFG",
                "allowed": "UZB",
                "type": CheckPointTypes.JD,
            },
            {
                "name": "Qo'qon",
                "code": "QQN",
                "base": "Qo'qon chegara punkti",
                "secondary": "Коканд КПП",
                "region": "Farg'ona",
                "dest": "KGZ",
                "allowed": "UZB",
                "type": CheckPointTypes.AVT,
            },
            {
                "name": "Toshkent Aeroporti",
                "code": "TASH-AIR",
                "base": "Toshkent Xalqaro Aeroporti",
                "secondary": "Ташкент Международный Аэропорт",
                "region": "Toshkent viloyati",
                "dest": "RUS",
                "allowed": "UZB",
                "type": CheckPointTypes.AIR,
            },
        ]

        for cp in checkpoints:
            try:
                checkpoint_type = self.cache['checkpoint_types'].get(cp["type"])
                border_region = self.cache['border_regions'].get(cp["region"])
                dest_country = self.cache['countries'].get(cp["dest"])
                allowed_country = self.cache['countries'].get(cp["allowed"])

                if not all([checkpoint_type, border_region, dest_country, allowed_country]):
                    print(f"  ⚠️  Missing dependencies for {cp['code']}, skipping")
                    continue

                obj, created = BorderCheckPoint.objects.get_or_create(
                    code=cp["code"],
                    defaults={
                        "checkpoint_type": checkpoint_type,
                        "name": cp["name"],
                        "name_base_language": cp["base"],
                        "name_secondary_language": cp["secondary"],
                        "border_region": border_region,
                        "destination_country": dest_country,
                        "allowed_citizen_country": allowed_country,
                        "status": BorderCheckPointStatus.ACTIVE,
                        "description": f"{cp['base']} orqali {cp['dest']} davlatiga chiqish mumkin.",
                    }
                )

                if not created:
                    obj.checkpoint_type = checkpoint_type
                    obj.name = cp["name"]
                    obj.name_base_language = cp["base"]
                    obj.name_secondary_language = cp["secondary"]
                    obj.border_region = border_region
                    obj.destination_country = dest_country
                    obj.allowed_citizen_country = allowed_country
                    obj.status = BorderCheckPointStatus.ACTIVE
                    obj.save()

                if created:
                    self.stats['border_checkpoints']['created'] += 1
                    print(f"  ✓ Created: {cp['code']} - {cp['name']}")
                else:
                    self.stats['border_checkpoints']['updated'] += 1
                    print(f"  ✓ Updated: {cp['code']} - {cp['name']}")
            except Exception as e:
                self.stats['border_checkpoints']['failed'] += 1
                print(f"  ✗ Failed: {cp['code']} - {str(e)}")

    def populate_transport_categories(self):
        """Populate transport categories"""
        from apps.crossings.models import TransportCategory

        categories = [
            {"code": "001", "uz": "Yengil avtomobil", "ru": "Легковой автомобиль"},
            {"code": "002", "uz": "Yuk mashinasi", "ru": "Грузовик"},
            {"code": "003", "uz": "Avtobus", "ru": "Автобус"},
            {"code": "AIR", "uz": "Aviatsiya", "ru": "Авиация"},
            {"code": "JD", "uz": "Temiryo'l", "ru": "Железнодорожный"},
            {"code": "AVT", "uz": "Yo'l", "ru": "Автотранспорт"},

        ]

        for cat_data in categories:
            try:
                obj, created = TransportCategory.objects.get_or_create(code=cat_data["code"])

                self.set_translation(obj, "uz", "name", cat_data["uz"])
                self.set_translation(obj, "ru", "name", cat_data["ru"])

                self.cache['transport_categories'][cat_data['code']] = obj

                if created:
                    self.stats['transport_categories']['created'] += 1
                    print(f"  ✓ Created: {cat_data['code']} - {cat_data['ru']}")
                else:
                    self.stats['transport_categories']['updated'] += 1
                    print(f"  ✓ Updated: {cat_data['code']} - {cat_data['ru']}")
            except Exception as e:
                self.stats['transport_categories']['failed'] += 1
                print(f"  ✗ Failed: {cat_data['code']} - {str(e)}")

    def populate_airplane_types(self):
        """Populate airplane types"""
        from apps.crossings.models import AirplaneType

        planes = [
            {"code": "A320", "name": "Airbus A320"},
            {"code": "B737", "name": "Boeing 737"},
            {"code": "IL76", "name": "Ilyushin Il-76"},
            {"code": "SU95", "name": "Sukhoi Superjet 100"},
            {"code": "TU154", "name": "Tupolev Tu-154"},
        ]

        for plane_data in planes:
            try:
                obj, created = AirplaneType.objects.get_or_create(
                    code=plane_data["code"],
                    defaults={"name": plane_data["name"]}
                )

                if not created:
                    obj.name = plane_data["name"]
                    obj.save()

                self.cache['airplane_types'][plane_data['code']] = obj

                if created:
                    self.stats['airplane_types']['created'] += 1
                    print(f"  ✓ Created: {plane_data['code']} - {plane_data['name']}")
                else:
                    self.stats['airplane_types']['updated'] += 1
                    print(f"  ✓ Updated: {plane_data['code']} - {plane_data['name']}")
            except Exception as e:
                self.stats['airplane_types']['failed'] += 1
                print(f"  ✗ Failed: {plane_data['code']} - {str(e)}")

    def populate_flight_plans(self):
        """Populate flight plans"""
        from apps.crossings.models import FlightPlan
        from apps.checkpoints.models import BorderCheckPoint
        from core.utils.constants import FlightDirections

        try:
            # Get required objects
            tashkent = self.cache['cities'].get("Toshkent")
            samarqand = self.cache['cities'].get("Samarqand")
            moskva = self.cache['cities'].get("Moskva")
            qozon = self.cache['cities'].get("Qozon")
            petersburg = self.cache['cities'].get("Sankt-Peterburg")

            transport_cat = self.cache['transport_categories'].get("AIR")
            tashkent_airport = BorderCheckPoint.objects.filter(code="TASH-AIR").first()

            if not all([tashkent, moskva, transport_cat, tashkent_airport]):
                print("  ⚠️  Missing dependencies for flight plans, skipping")
                return

            cities = [tashkent, samarqand, moskva, qozon, petersburg]
            cities = [c for c in cities if c is not None]  # Filter None values

            if len(cities) < 2:
                print("  ⚠️  Not enough cities for flight plans, skipping")
                return

            airplane_types = list(self.cache['airplane_types'].values())
            if not airplane_types:
                print("  ⚠️  No airplane types found, skipping flight plans")
                return

            now = timezone.now()
            flights = [
                {"num": "HY101", "dep_idx": 0, "dest_idx": min(2, len(cities) - 1), "plane_idx": 0},
                {"num": "HY202", "dep_idx": min(1, len(cities) - 1), "dest_idx": min(2, len(cities) - 1),
                 "plane_idx": min(1, len(airplane_types) - 1)},
                {"num": "HY303", "dep_idx": 0, "dest_idx": min(3, len(cities) - 1),
                 "plane_idx": min(2, len(airplane_types) - 1)},
            ]

            for i, flight_data in enumerate(flights):
                try:
                    dep_city = cities[flight_data["dep_idx"]]
                    dest_city = cities[flight_data["dest_idx"]]
                    airplane = airplane_types[flight_data["plane_idx"]]

                    arr_time = now + timedelta(days=i, hours=2)
                    dep_time = arr_time + timedelta(hours=3)

                    obj, created = FlightPlan.objects.get_or_create(
                        flight_number=flight_data["num"],
                        scheduled_arrival_time=arr_time,
                        defaults={
                            "direction": FlightDirections.ARRIVAL,
                            "departure_city": dep_city,
                            "destination_city": dest_city,
                            "transit_city": None,
                            "airplane_type": airplane,
                            "registration_number": f"REG-{100 + i}",
                            "transport_category": transport_cat,
                            "is_foreign_flight": True,
                            "scheduled_departure_time": dep_time,
                            "total_passengers": 150 + i * 10,
                            "crew_count": 10,
                            "checkpoint": tashkent_airport,
                            "notes": "Test flight data",
                        }
                    )

                    if created:
                        self.stats['flight_plans']['created'] += 1
                        print(f"  ✓ Created: {flight_data['num']}")
                    else:
                        self.stats['flight_plans']['updated'] += 1
                        print(f"  ✓ Updated: {flight_data['num']}")
                except Exception as e:
                    self.stats['flight_plans']['failed'] += 1
                    print(f"  ✗ Failed: {flight_data['num']} - {str(e)}")
        except Exception as e:
            print(f"  ✗ Flight plans population failed: {str(e)}")

    def populate_genders(self):
        """Populate genders"""
        from apps.crossings.models import Gender
        from core.utils.constants import GenderTypes

        genders = [
            {"code": GenderTypes.MALE, "uz": "Erkak", "ru": "Мужчина"},
            {"code": GenderTypes.FEMALE, "uz": "Ayol", "ru": "Женщина"},
            {"code": GenderTypes.UNKNOWN, "uz": "Aniq emas", "ru": "Неопределён"},
        ]

        for gender_data in genders:
            try:
                obj, created = Gender.objects.get_or_create(
                    code=gender_data["code"],
                    defaults={"is_active": True}
                )

                if not created:
                    obj.is_active = True
                    obj.save()

                self.set_translation(obj, "uz", "name", gender_data["uz"])
                self.set_translation(obj, "ru", "name", gender_data["ru"])

                if created:
                    self.stats['genders']['created'] += 1
                    print(f"  ✓ Created: {gender_data['code']}")
                else:
                    self.stats['genders']['updated'] += 1
                    print(f"  ✓ Updated: {gender_data['code']}")
            except Exception as e:
                self.stats['genders']['failed'] += 1
                print(f"  ✗ Failed: {gender_data['code']} - {str(e)}")

    def populate_document_types(self):
        """Populate document types"""
        from apps.crossings.models import DocumentType

        documents = [
            {'code': 'IGDC', 'direction': '', 'is_uzb': False, 'requires_visa': True,
             'name_ru': 'Иностранный документ', 'name_uz': 'Chet el hujjati'},
            {'code': 'P', 'direction': 'ENTRY', 'is_uzb': True, 'requires_visa': False,
             'name_ru': 'Паспорт', 'name_uz': 'Pasport'},
            {'code': 'PD', 'direction': '', 'is_uzb': True, 'requires_visa': False,
             'name_ru': 'Дип. паспорт', 'name_uz': 'Diplomatik pasport'},
            {'code': 'PT', 'direction': '', 'is_uzb': True, 'requires_visa': False,
             'name_ru': 'Документ ЛБГ', 'name_uz': 'LBG hujjati'},
            {'code': 'RETS', 'direction': 'ENTRY', 'is_uzb': True, 'requires_visa': False,
             'name_ru': 'Сертификат возвращения', 'name_uz': 'Qaytish sertifikati'},
            {'code': 'LRET', 'direction': '', 'is_uzb': False, 'requires_visa': True,
             'name_ru': 'Сертификат возвращения ЛБГ', 'name_uz': 'LBG qaytish sertifikati'},
            {'code': 'LPT', 'direction': '', 'is_uzb': False, 'requires_visa': True,
             'name_ru': 'Документ ЛБГ', 'name_uz': 'LBG hujjati'},
            {'code': 'IU', 'direction': '', 'is_uzb': True, 'requires_visa': False,
             'name_ru': 'ID-карта', 'name_uz': 'ID-karta'},
        ]

        for doc_data in documents:
            try:
                obj, created = DocumentType.objects.get_or_create(
                    code=doc_data['code'],
                    defaults={
                        'direction': doc_data['direction'],
                        'is_uzb_document': doc_data['is_uzb'],
                        'requires_visa': doc_data['requires_visa'],
                        'is_active': True
                    }
                )

                if not created:
                    obj.direction = doc_data['direction']
                    obj.is_uzb_document = doc_data['is_uzb']
                    obj.requires_visa = doc_data['requires_visa']
                    obj.is_active = True
                    obj.save()

                self.set_translation(obj, "uz", "name", doc_data["name_uz"])
                self.set_translation(obj, "ru", "name", doc_data["name_ru"])

                if created:
                    self.stats['document_types']['created'] += 1
                    print(f"  ✓ Created: {doc_data['code']} - {doc_data['name_ru']}")
                else:
                    self.stats['document_types']['updated'] += 1
                    print(f"  ✓ Updated: {doc_data['code']} - {doc_data['name_ru']}")
            except Exception as e:
                self.stats['document_types']['failed'] += 1
                print(f"  ✗ Failed: {doc_data['code']} - {str(e)}")

    def populate_stay_durations(self):
        """Populate stay durations"""
        from apps.crossings.models import StayDuration

        durations = [
            {'code': '1', 'name_ru': '8 суток', 'name_uz': '8 sutka'},
            {'code': '2', 'name_ru': 'до 3-х дней', 'name_uz': '3 kungacha'},
            {'code': '3', 'name_ru': 'до 1-й недели', 'name_uz': '1 haftagacha'},
            {'code': '4', 'name_ru': 'до 1-го месяца', 'name_uz': '1 oygacha'},
            {'code': '5', 'name_ru': 'до 3-х месяцев', 'name_uz': '3 oygacha'},
            {'code': '6', 'name_ru': 'до 6-и месяцев', 'name_uz': '6 oygacha'},
            {'code': '7', 'name_ru': 'до 1-го года', 'name_uz': '1 yilgacha'},
            {'code': '8', 'name_ru': 'до 2-х лет', 'name_uz': '2 yilgacha'},
            {'code': '9', 'name_ru': 'до 3-х лет', 'name_uz': '3 yilgacha'},
            {'code': '10', 'name_ru': 'свыше 3-х лет', 'name_uz': '3 yildan ortiq'},
        ]

        for duration_data in durations:
            try:
                obj, created = StayDuration.objects.get_or_create(
                    code=duration_data['code'],
                    defaults={'is_active': True}
                )

                if not created:
                    obj.is_active = True
                    obj.save()

                self.set_translation(obj, "uz", "name", duration_data["name_uz"])
                self.set_translation(obj, "ru", "name", duration_data["name_ru"])

                if created:
                    self.stats['stay_durations']['created'] += 1
                    print(f"  ✓ Created: {duration_data['code']} - {duration_data['name_ru']}")
                else:
                    self.stats['stay_durations']['updated'] += 1
                    print(f"  ✓ Updated: {duration_data['code']} - {duration_data['name_ru']}")
            except Exception as e:
                self.stats['stay_durations']['failed'] += 1
                print(f"  ✗ Failed: {duration_data['code']} - {str(e)}")

    def populate_violation_types(self):
        """Populate violation types"""
        from apps.crossings.models import ViolationType

        violation_types = [
            {'code': 1, 'order': 1, 'name_ru': 'Отсутствие/ввоз регистрационной записи',
             'name_uz': 'Ro\'yxatga olish yozuvi yo\'qligi/olib kirish'},
            {'code': 2, 'order': 2, 'name_ru': 'Отсутствие визы иностранного государства',
             'name_uz': 'Xorijiy davlat vizasi yo\'qligi'},
            {'code': 3, 'order': 3, 'name_ru': 'Отсутствие визы Республики Узбекистан',
             'name_uz': 'O\'zbekiston Respublikasi vizasi yo\'qligi'},
            {'code': 4, 'order': 4, 'name_ru': 'Отсутствие транзитной визы иностранного государства',
             'name_uz': 'Xorijiy davlat tranzit vizasi yo\'qligi'},
            {'code': 5, 'order': 5, 'name_ru': 'Отсутствие транзитной визы Республики Узбекистан',
             'name_uz': 'O\'zbekiston Respublikasi tranzit vizasi yo\'qligi'},
            {'code': 6, 'order': 6, 'name_ru': 'Истечение срока действия паспорта',
             'name_uz': 'Pasport amal qilish muddati tugashi'},
            {'code': 7, 'order': 7, 'name_ru': 'Истечение срока действия удостоверения',
             'name_uz': 'Guvohnoma amal qilish muddati tugashi'},
            {'code': 8, 'order': 8, 'name_ru': 'Истечение срока действия списков резервов',
             'name_uz': 'Zaxira ro\'yxatlari amal qilish muddati tugashi'},
            {'code': 9, 'order': 9, 'name_ru': 'Истечение срока визы иностранного государства',
             'name_uz': 'Xorijiy davlat vizasi muddati tugashi'},
            {'code': 10, 'order': 10, 'name_ru': 'Истечение срока визы Республики Узбекистан',
             'name_uz': 'O\'zbekiston Respublikasi vizasi muddati tugashi'},
            {'code': 11, 'order': 11, 'name_ru': 'Истечение срока транзитной визы иностранного государства',
             'name_uz': 'Xorijiy davlat tranzit vizasi muddati tugashi'},
            {'code': 12, 'order': 12, 'name_ru': 'Истечение срока транзитной визы Республики Узбекистан',
             'name_uz': 'O\'zbekiston Respublikasi tranzit vizasi muddati tugashi'},
        ]

        for vt_data in violation_types:
            try:
                obj, created = ViolationType.objects.get_or_create(
                    code=vt_data['code'],
                    defaults={'order': vt_data['order'], 'is_active': True}
                )

                if not created:
                    obj.order = vt_data['order']
                    obj.is_active = True
                    obj.save()

                self.set_translation(obj, "uz", "name", vt_data["name_uz"])
                self.set_translation(obj, "ru", "name", vt_data["name_ru"])

                if created:
                    self.stats['violation_types']['created'] += 1
                    print(f"  ✓ Created: Code {vt_data['code']} - {vt_data['name_ru']}")
                else:
                    self.stats['violation_types']['updated'] += 1
                    print(f"  ✓ Updated: Code {vt_data['code']} - {vt_data['name_ru']}")
            except Exception as e:
                self.stats['violation_types']['failed'] += 1
                print(f"  ✗ Failed: Code {vt_data['code']} - {str(e)}")

    def populate_visa_types(self):
        """Populate visa types"""
        from apps.crossings.models import VisaType

        visa_types = [
            {"code": "TOURIST", "uz": "Turist", "ru": "Туристическая"},
            {"code": "BUSINESS", "uz": "Biznes", "ru": "Бизнес"},
            {"code": "TRANSIT", "uz": "Tranzit", "ru": "Транзитная"},
            {"code": "STUDENT", "uz": "Talaba", "ru": "Студенческая"},
            {"code": "DIPLOMATIC", "uz": "Diplomatik", "ru": "Дипломатическая"},
        ]

        for vt_data in visa_types:
            try:
                obj, created = VisaType.objects.get_or_create(
                    code=vt_data["code"],
                    defaults={"is_active": True}
                )

                if not created:
                    obj.is_active = True
                    obj.save()

                self.set_translation(obj, "uz", "name", vt_data["uz"])
                self.set_translation(obj, "ru", "name", vt_data["ru"])

                if created:
                    self.stats['visa_types']['created'] += 1
                    print(f"  ✓ Created: {vt_data['code']}")
                else:
                    self.stats['visa_types']['updated'] += 1
                    print(f"  ✓ Updated: {vt_data['code']}")
            except Exception as e:
                self.stats['visa_types']['failed'] += 1
                print(f"  ✗ Failed: {vt_data['code']} - {str(e)}")

    def populate_travel_purposes(self):
        """Populate travel purposes"""
        from apps.crossings.models import TravelPurpose

        travel_purposes = [
            {"code": "TOURISM", "uz": "Sayyohlik", "ru": "Туризм"},
            {"code": "BUSINESS", "uz": "Biznes", "ru": "Бизнес"},
            {"code": "STUDY", "uz": "O'qish", "ru": "Учёба"},
            {"code": "WORK", "uz": "Ish", "ru": "Работа"},
            {"code": "VISIT", "uz": "Tashrif", "ru": "Визит"},
        ]

        for tp_data in travel_purposes:
            try:
                obj, created = TravelPurpose.objects.get_or_create(
                    code=tp_data["code"],
                    defaults={"is_active": True}
                )

                if not created:
                    obj.is_active = True
                    obj.save()

                self.set_translation(obj, "uz", "name", tp_data["uz"])
                self.set_translation(obj, "ru", "name", tp_data["ru"])

                if created:
                    self.stats['travel_purposes']['created'] += 1
                    print(f"  ✓ Created: {tp_data['code']}")
                else:
                    self.stats['travel_purposes']['updated'] += 1
                    print(f"  ✓ Updated: {tp_data['code']}")
            except Exception as e:
                self.stats['travel_purposes']['failed'] += 1
                print(f"  ✗ Failed: {tp_data['code']} - {str(e)}")

    def populate_applications(self):
        """Populate applications"""
        from apps.user.models import Application

        applications = [
            {'name_ru': 'Управление пользователями', 'name_uz': 'Foydalanuvchilar boshqaruvi'},
            {'name_ru': 'Отчеты', 'name_uz': 'Hisobotlar'},
            {'name_ru': 'Финансы', 'name_uz': 'Moliya'},
            {'name_ru': 'Склад', 'name_uz': 'Ombor'},
            {'name_ru': 'Продажи', 'name_uz': 'Sotuvlar'},
        ]

        for app_data in applications:
            try:
                # Check if exists by translation
                existing = Application.objects.filter(
                    translations__name=app_data['name_ru']
                ).first()

                if existing:
                    obj = existing
                    created = False
                else:
                    obj = Application.objects.create()
                    created = True

                self.set_translation(obj, "uz", "name", app_data["name_uz"])
                self.set_translation(obj, "ru", "name", app_data["name_ru"])

                if created:
                    self.stats['applications']['created'] += 1
                    print(f"  ✓ Created: {app_data['name_ru']}")
                else:
                    self.stats['applications']['updated'] += 1
                    print(f"  ✓ Updated: {app_data['name_ru']}")
            except Exception as e:
                self.stats['applications']['failed'] += 1
                print(f"  ✗ Failed: {app_data['name_ru']} - {str(e)}")

    def populate_programs(self):
        """Populate programs"""
        from apps.user.models import Program

        programs = [
            {'code': 'USR', 'name_ru': 'Пользователи', 'name_uz': 'Foydalanuvchilar'},
            {'code': 'RPT', 'name_ru': 'Отчеты', 'name_uz': 'Hisobotlar'},
            {'code': 'FIN', 'name_ru': 'Финансы', 'name_uz': 'Moliya'},
            {'code': 'INV', 'name_ru': 'Складской учет', 'name_uz': 'Ombor hisobi'},
            {'code': 'SAL', 'name_ru': 'Продажи', 'name_uz': 'Sotuvlar'},
        ]

        for prog_data in programs:
            try:
                obj, created = Program.objects.get_or_create(code=prog_data['code'])

                self.set_translation(obj, "uz", "name", prog_data["name_uz"])
                self.set_translation(obj, "ru", "name", prog_data["name_ru"])

                if created:
                    self.stats['programs']['created'] += 1
                    print(f"  ✓ Created: {prog_data['code']}")
                else:
                    self.stats['programs']['updated'] += 1
                    print(f"  ✓ Updated: {prog_data['code']}")
            except Exception as e:
                self.stats['programs']['failed'] += 1
                print(f"  ✗ Failed: {prog_data['code']} - {str(e)}")

    def populate_permissions(self):
        """Populate permissions"""
        from apps.user.models import CustomPermission

        permissions = [
            {'code': 'VIEW_USER', 'name_ru': 'Просмотр пользователей', 'name_uz': 'Foydalanuvchilarni ko\'rish'},
            {'code': 'ADD_USER', 'name_ru': 'Добавление пользователей', 'name_uz': 'Foydalanuvchi qo\'shish'},
            {'code': 'EDIT_USER', 'name_ru': 'Редактирование пользователей', 'name_uz': 'Foydalanuvchini tahrirlash'},
            {'code': 'DEL_USER', 'name_ru': 'Удаление пользователей', 'name_uz': 'Foydalanuvchini o\'chirish'},
            {'code': 'VIEW_REPORT', 'name_ru': 'Просмотр отчетов', 'name_uz': 'Hisobotlarni ko\'rish'},
        ]

        for perm_data in permissions:
            try:
                obj, created = CustomPermission.objects.get_or_create(
                    permission_code=perm_data['code']
                )

                self.set_translation(obj, "uz", "name", perm_data["name_uz"])
                self.set_translation(obj, "ru", "name", perm_data["name_ru"])

                if created:
                    self.stats['permissions']['created'] += 1
                    print(f"  ✓ Created: {perm_data['code']}")
                else:
                    self.stats['permissions']['updated'] += 1
                    print(f"  ✓ Updated: {perm_data['code']}")
            except Exception as e:
                self.stats['permissions']['failed'] += 1
                print(f"  ✗ Failed: {perm_data['code']} - {str(e)}")

    def populate_roles(self):
        """Populate roles"""
        from apps.user.models import Role, Application, Program, CustomPermission

        try:
            apps = list(Application.objects.all()[:2])
            programs = list(Program.objects.all()[:2])
            perms = list(CustomPermission.objects.all()[:3])

            if not apps:
                print("  ⚠️  No applications found, skipping roles")
                return

            roles = [
                'Администратор',
                'Менеджер',
                'Финансист',
                'Кладовщик',
                'Продавец',
            ]

            for idx, role_name in enumerate(roles):
                try:
                    app = apps[idx % len(apps)] if apps else None
                    if not app:
                        print(f"  ⚠️  No application for role {role_name}, skipping")
                        continue

                    obj, created = Role.objects.get_or_create(
                        name=role_name,
                        defaults={'application': app}
                    )

                    if not created:
                        obj.application = app
                        obj.save()

                    if perms:
                        obj.permissions.set(perms)
                    if programs:
                        obj.programs.set(programs)

                    if created:
                        self.stats['roles']['created'] += 1
                        print(f"  ✓ Created: {role_name}")
                    else:
                        self.stats['roles']['updated'] += 1
                        print(f"  ✓ Updated: {role_name}")
                except Exception as e:
                    self.stats['roles']['failed'] += 1
                    print(f"  ✗ Failed: {role_name} - {str(e)}")
        except Exception as e:
            print(f"  ✗ Roles population failed: {str(e)}")

    def populate_train_schedules(self):
        """Populate train schedules"""
        from apps.crossings.models import TrainSchedule
        from apps.checkpoints.models import BorderCheckPoint
        from core.utils.constants import TrainDirections

        try:
            # Get required objects
            transport_cat = self.cache['transport_categories'].get("JD")
            if not transport_cat:
                print("  ⚠️  Transport category 'Temiryo'l' not found, skipping train schedules")
                return

            # Get checkpoint (railway type)
            checkpoint = BorderCheckPoint.objects.filter(
                checkpoint_type__code='JD'
            ).first()

            if not checkpoint:
                print("  ⚠️  Railway checkpoint not found, skipping train schedules")
                return

            # Get cities from cache
            tashkent = self.cache['cities'].get('Toshkent')
            samarkand = self.cache['cities'].get('Samarqand')
            moscow = self.cache['cities'].get('Moskva')
            almaty = self.cache['cities'].get('Olmaota')
            kazan = self.cache['cities'].get('Qozon')

            if not all([tashkent, moscow]):
                print("  ⚠️  Required cities not found, skipping train schedules")
                return

            # Base time for schedules
            base_time = timezone.now().replace(hour=8, minute=0, second=0, microsecond=0)

            # Define train schedules
            train_schedules = [
                {
                    'train_number': '8804',
                    'direction': TrainDirections.ARRIVAL,
                    'departure_city': moscow,
                    'destination_city': tashkent,
                    'transit_city': samarkand if samarkand else None,
                    'scheduled_arrival': base_time,
                    'scheduled_departure': base_time + timedelta(hours=2),
                },
                {
                    'train_number': '002',
                    'direction': TrainDirections.DEPARTURE,
                    'departure_city': tashkent,
                    'destination_city': moscow,
                    'transit_city': samarkand if samarkand else None,
                    'scheduled_arrival': base_time + timedelta(hours=4),
                    'scheduled_departure': base_time + timedelta(hours=6),
                },
                {
                    'train_number': '8002',
                    'direction': TrainDirections.ARRIVAL,
                    'departure_city': almaty if almaty else moscow,
                    'destination_city': tashkent,
                    'transit_city': None,
                    'scheduled_arrival': base_time + timedelta(hours=8),
                    'scheduled_departure': base_time + timedelta(hours=10),
                },
                {
                    'train_number': '662',
                    'direction': TrainDirections.TRANSIT,
                    'departure_city': moscow,
                    'destination_city': almaty if almaty else tashkent,
                    'transit_city': tashkent,
                    'scheduled_arrival': base_time + timedelta(hours=12),
                    'scheduled_departure': base_time + timedelta(hours=14),
                },
            ]

            # Add more schedules for next 3 days
            for day_offset in range(1, 4):
                for base_schedule in train_schedules[:2]:  # Only first 2 trains
                    train_schedules.append({
                        **base_schedule,
                        'scheduled_arrival': base_schedule['scheduled_arrival'] + timedelta(days=day_offset),
                        'scheduled_departure': base_schedule['scheduled_departure'] + timedelta(days=day_offset),
                    })

            # Create or update train schedules
            for schedule_data in train_schedules:
                try:
                    # Check if train schedule already exists
                    existing = TrainSchedule.objects.filter(
                        train_number=schedule_data['train_number'],
                        scheduled_arrival_time=schedule_data['scheduled_arrival'],
                        checkpoint=checkpoint
                    ).first()

                    if existing:
                        # Update existing
                        existing.direction = schedule_data['direction']
                        existing.departure_city = schedule_data['departure_city']
                        existing.destination_city = schedule_data['destination_city']
                        existing.transit_city = schedule_data.get('transit_city')
                        existing.scheduled_arrival_time = schedule_data['scheduled_arrival']
                        existing.scheduled_departure_time = schedule_data['scheduled_departure']
                        existing.transport_category = transport_cat
                        existing.checkpoint = checkpoint
                        existing.is_active = True
                        existing.save()

                        self.stats['train_schedules']['updated'] += 1
                        print(f"  ✓ Updated: Train {schedule_data['train_number']} - "
                              f"{schedule_data['departure_city'].safe_translation_getter('name', any_language=True)} → "
                              f"{schedule_data['destination_city'].safe_translation_getter('name', any_language=True)}")
                    else:
                        # Create new
                        train = TrainSchedule.objects.create(
                            train_number=schedule_data['train_number'],
                            direction=schedule_data['direction'],
                            departure_city=schedule_data['departure_city'],
                            destination_city=schedule_data['destination_city'],
                            transit_city=schedule_data.get('transit_city'),
                            transport_category=transport_cat,
                            scheduled_arrival_time=schedule_data['scheduled_arrival'],
                            scheduled_departure_time=schedule_data['scheduled_departure'],
                            checkpoint=checkpoint,
                            is_active=True
                        )

                        self.stats['train_schedules']['created'] += 1
                        print(f"  ✓ Created: Train {schedule_data['train_number']} - "
                              f"{schedule_data['departure_city'].safe_translation_getter('name', any_language=True)} → "
                              f"{schedule_data['destination_city'].safe_translation_getter('name', any_language=True)}")

                except Exception as e:
                    self.stats['train_schedules']['failed'] += 1
                    print(f"  ✗ Failed: Train {schedule_data['train_number']} - {str(e)}")

        except Exception as e:
            print(f"  ✗ Train schedules population failed: {str(e)}")
            import traceback
            traceback.print_exc()

    def populate_vehicle_schedules(self):
        """Populate vehicle schedules"""
        from apps.crossings.models.vehicle_schedule import VehicleSchedule
        from apps.checkpoints.models import BorderCheckPoint
        from core.utils.constants import VehicleDirections

        try:
            transport_cat = self.cache['transport_categories'].get("AVT")
            if not transport_cat:
                print("  ⚠️  Transport category 'Yo'l' not found, skipping vehicle schedules")
                return

            # Get checkpoint (road/land type)
            checkpoint = BorderCheckPoint.objects.filter(
                checkpoint_type__code='AVT'
            ).first()

            if not checkpoint:
                print("  ⚠️  Road checkpoint not found, skipping vehicle schedules")
                return

            # Get cities from cache
            tashkent = self.cache['cities'].get('Toshkent')
            samarkand = self.cache['cities'].get('Samarqand')
            astana = self.cache['cities'].get('Astana')
            olmaota = self.cache['cities'].get('Olmaota')
            moskva = self.cache['cities'].get('Moskva')

            if not tashkent:
                print("  ⚠️  Tashkent city not found, skipping vehicle schedules")
                return

            # Base time for schedules
            base_time = timezone.now().replace(hour=6, minute=0, second=0, microsecond=0)

            # Define vehicle schedules
            vehicle_schedules = [
                {
                    'vehicle_number': 'MH-120 OSH-A',
                    'direction': VehicleDirections.ARRIVAL,
                    'departure_city': astana,
                    'destination_city': tashkent,
                    'scheduled_arrival': base_time,
                    'scheduled_departure': base_time + timedelta(minutes=30),
                },
                {
                    'vehicle_number': '777 OSH-ANI',
                    'direction': VehicleDirections.DEPARTURE,
                    'departure_city': olmaota,
                    'destination_city': tashkent,
                    'scheduled_arrival': base_time + timedelta(hours=2),
                    'scheduled_departure': base_time + timedelta(hours=2, minutes=30),
                },
                {
                    'vehicle_number': '26',
                    'direction': VehicleDirections.ARRIVAL,
                    'departure_city': samarkand,
                    'destination_city': astana,
                    'scheduled_arrival': base_time + timedelta(hours=4),
                    'scheduled_departure': base_time + timedelta(hours=4, minutes=30),
                },
                {
                    'vehicle_number': 'TAS-SAM-100',
                    'direction': VehicleDirections.DEPARTURE,
                    'departure_city': tashkent,
                    'destination_city': olmaota,
                    'scheduled_arrival': base_time + timedelta(hours=6),
                    'scheduled_departure': base_time + timedelta(hours=6, minutes=30),
                },
                {
                    'vehicle_number': 'BUX-001',
                    'direction': VehicleDirections.TRANSIT,
                    'departure_city': moskva,
                    'destination_city': samarkand,
                    'scheduled_arrival': base_time + timedelta(hours=8),
                    'scheduled_departure': base_time + timedelta(hours=8, minutes=45),
                },
                {
                    'vehicle_number': 'OSH-042',
                    'direction': VehicleDirections.ARRIVAL,
                    'departure_city': moskva,
                    'destination_city': tashkent,
                    'scheduled_arrival': base_time + timedelta(hours=10),
                    'scheduled_departure': base_time + timedelta(hours=10, minutes=30),
                },
                {
                    'vehicle_number': 'AND-777',
                    'direction': VehicleDirections.DEPARTURE,
                    'departure_city': tashkent,
                    'destination_city': astana,
                    'scheduled_arrival': base_time + timedelta(hours=12),
                    'scheduled_departure': base_time + timedelta(hours=12, minutes=30),
                },
                {
                    'vehicle_number': 'SAM-BUS-05',
                    'direction': VehicleDirections.ARRIVAL,
                    'departure_city': samarkand,
                    'destination_city': moskva,
                    'scheduled_arrival': base_time + timedelta(hours=14),
                    'scheduled_departure': base_time + timedelta(hours=14, minutes=30),
                },
            ]

            # Add more schedules for next 3 days
            for day_offset in range(1, 4):
                for base_schedule in vehicle_schedules[:4]:  # First 4 vehicles repeated daily
                    vehicle_schedules.append({
                        **base_schedule,
                        'scheduled_arrival': base_schedule['scheduled_arrival'] + timedelta(days=day_offset),
                        'scheduled_departure': base_schedule['scheduled_departure'] + timedelta(days=day_offset),
                    })

            # Create or update vehicle schedules
            for schedule_data in vehicle_schedules:
                try:
                    # Check if vehicle schedule already exists
                    existing = VehicleSchedule.objects.filter(
                        vehicle_number=schedule_data['vehicle_number'],
                        scheduled_arrival_time=schedule_data['scheduled_arrival'],
                        checkpoint=checkpoint
                    ).first()

                    if existing:
                        # Update existing
                        existing.direction = schedule_data['direction']
                        existing.departure_city = schedule_data['departure_city']
                        existing.destination_city = schedule_data['destination_city']
                        existing.scheduled_arrival_time = schedule_data['scheduled_arrival']
                        existing.scheduled_departure_time = schedule_data['scheduled_departure']
                        existing.transport_category = transport_cat
                        existing.checkpoint = checkpoint
                        existing.is_active = True
                        existing.save()

                        self.stats['vehicle_schedules']['updated'] += 1
                        print(f"  ✓ Updated: Vehicle {schedule_data['vehicle_number']} - "
                              f"{schedule_data['departure_city'].safe_translation_getter('name', any_language=True)} → "
                              f"{schedule_data['destination_city'].safe_translation_getter('name', any_language=True)}")
                    else:
                        # Create new
                        vehicle = VehicleSchedule.objects.create(
                            vehicle_number=schedule_data['vehicle_number'],
                            direction=schedule_data['direction'],
                            departure_city=schedule_data['departure_city'],
                            destination_city=schedule_data['destination_city'],
                            transport_category=transport_cat,
                            scheduled_arrival_time=schedule_data['scheduled_arrival'],
                            scheduled_departure_time=schedule_data['scheduled_departure'],
                            checkpoint=checkpoint,
                            is_active=True
                        )

                        self.stats['vehicle_schedules']['created'] += 1
                        print(f"  ✓ Created: Vehicle {schedule_data['vehicle_number']} - "
                              f"{schedule_data['departure_city'].safe_translation_getter('name', any_language=True)} → "
                              f"{schedule_data['destination_city'].safe_translation_getter('name', any_language=True)}")

                except Exception as e:
                    self.stats['vehicle_schedules']['failed'] += 1
                    print(f"  ✗ Failed: Vehicle {schedule_data['vehicle_number']} - {str(e)}")

        except Exception as e:
            print(f"  ✗ Vehicle schedules population failed: {str(e)}")
            import traceback
            traceback.print_exc()

    def print_summary(self):
        """Print summary statistics"""
        print("\n" + "=" * 80)
        print(" " * 25 + "POPULATION SUMMARY")
        print("=" * 80)

        total_created = 0
        total_updated = 0
        total_failed = 0

        for model_name, stats in self.stats.items():
            created = stats['created']
            updated = stats['updated']
            failed = stats['failed']

            total_created += created
            total_updated += updated
            total_failed += failed

            status = "✅" if failed == 0 else "⚠️"
            print(f"{status} {model_name.replace('_', ' ').title():<25} | "
                  f"Created: {created:>3} | Updated: {updated:>3} | Failed: {failed:>3}")

        print("=" * 80)
        print(f"{'TOTAL':<27} | Created: {total_created:>3} | "
              f"Updated: {total_updated:>3} | Failed: {total_failed:>3}")
        print("=" * 80)

        if total_failed > 0:
            print(f"\n⚠️  WARNING: {total_failed} operations failed. Check logs above for details.")
        else:
            print("\n✅ All data populated successfully!")

    def run(self):
        """Run all population scripts"""
        print("\n" + "=" * 80)
        print(" " * 20 + "STARTING DATA POPULATION")
        print("=" * 80 + "\n")

        # Location data first (base dependencies)
        print("📍 [1/18] Populating Countries...")
        self.safe_create_or_update("Countries", self.populate_countries)

        print("\n📍 [2/18] Populating Cities...")
        self.safe_create_or_update("Cities", self.populate_cities)

        # Border infrastructure
        print("\n🏛️  [3/18] Populating Border Regions...")
        self.safe_create_or_update("Border Regions", self.populate_border_regions)

        print("\n🏛️  [4/18] Populating Checkpoint Types...")
        self.safe_create_or_update("Checkpoint Types", self.populate_checkpoint_types)

        print("\n🏛️  [5/18] Populating Border Checkpoints...")
        self.safe_create_or_update("Border Checkpoints", self.populate_border_checkpoints)

        # Transport related
        print("\n🚗 [6/18] Populating Transport Categories...")
        self.safe_create_or_update("Transport Categories", self.populate_transport_categories)

        print("\n✈️  [7/18] Populating Airplane Types...")
        self.safe_create_or_update("Airplane Types", self.populate_airplane_types)

        print("\n✈️  [8/18] Populating Flight Plans...")
        self.safe_create_or_update("Flight Plans", self.populate_flight_plans)

        print("\n🚂 [9/19] Populating Train Schedules...")
        self.safe_create_or_update("Train Schedules", self.populate_train_schedules)

        print("\n🚂 [9/19] Populating Vehicle Schedules...")
        self.safe_create_or_update("Vehicle Schedules", self.populate_vehicle_schedules)

        # Crossing related
        print("\n👤 [10/19] Populating Genders...")
        self.safe_create_or_update("Genders", self.populate_genders)

        print("\n📄 [11/19] Populating Document Types...")
        self.safe_create_or_update("Document Types", self.populate_document_types)

        print("\n⏱️  [12/19] Populating Stay Durations...")
        self.safe_create_or_update("Stay Durations", self.populate_stay_durations)

        print("\n⚠️  [13/19] Populating Violation Types...")
        self.safe_create_or_update("Violation Types", self.populate_violation_types)

        print("\n🛂 [14/19] Populating Visa Types...")
        self.safe_create_or_update("Visa Types", self.populate_visa_types)

        print("\n🎯 [15/19] Populating Travel Purposes...")
        self.safe_create_or_update("Travel Purposes", self.populate_travel_purposes)

        # User management
        print("\n👥 [16/19] Populating Applications...")
        self.safe_create_or_update("Applications", self.populate_applications)

        print("\n📋 [17/19] Populating Programs...")
        self.safe_create_or_update("Programs", self.populate_programs)

        print("\n🔐 [18/19] Populating Permissions...")
        self.safe_create_or_update("Permissions", self.populate_permissions)

        print("\n👔 [19/19] Populating Roles...")
        self.safe_create_or_update("Roles", self.populate_roles)

        # Print summary
        self.print_summary()


def populate_all_data():
    """Main entry point for populating all data"""
    try:
        populator = DataPopulator()
        populator.run()
    except Exception as e:
        print(f"\n❌ CRITICAL ERROR: Data population failed with error: {str(e)}")
        import traceback
        traceback.print_exc()


populate_all_data()