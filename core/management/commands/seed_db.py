import os
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import Brand, Phone, Seller, SparePart

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed the database with sample data'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...')

        admin_email = os.environ.get('SEED_ADMIN_EMAIL', 'isihaka4omary@gmail.com')
        admin_password = os.environ.get('SEED_ADMIN_PASSWORD', 'admin12345')
        admin = User.objects.filter(email=admin_email).first()
        if admin is None:
            admin = User(
                email=admin_email,
                full_name='System Admin',
                role='admin',
                is_staff=True,
                is_superuser=True,
            )
            admin.set_password(admin_password)
            admin.save()
            self.stdout.write(self.style.SUCCESS(f'Admin user created ({admin_email})'))
        else:
            self.stdout.write(f'Admin user already exists ({admin_email})')

        # Create brands
        brand_names = [
            'Samsung', 'Tecno', 'Infinix', 'Apple', 'Redmi',
            'Realme', 'Oppo', 'Vivo', 'Huawei', 'Google Pixel'
        ]
        brands = {}
        for name in brand_names:
            brand, _ = Brand.objects.get_or_create(brand_name=name)
            brands[name] = brand
        self.stdout.write(self.style.SUCCESS(f'Created {len(brands)} brands'))

        # Create phones
        phones_data = [
            ('Samsung', 'Galaxy S24 Ultra', 2024, '6.8 inches', 'Snapdragon 8 Gen 3', '12GB', '256GB/512GB/1TB', '5000mAh', '200MP + 50MP + 12MP + 10MP', 'Android 14'),
            ('Samsung', 'Galaxy S24', 2024, '6.2 inches', 'Exynos 2400', '8GB', '128GB/256GB', '4000mAh', '50MP + 12MP + 10MP', 'Android 14'),
            ('Samsung', 'Galaxy A15', 2024, '6.5 inches', 'Mediatek Helio G99', '4GB/6GB/8GB', '128GB', '5000mAh', '50MP + 5MP + 2MP', 'Android 14'),
            ('Samsung', 'Galaxy A25', 2024, '6.5 inches', 'Exynos 1280', '6GB/8GB', '128GB', '5000mAh', '50MP + 8MP + 2MP', 'Android 14'),
            ('Samsung', 'Galaxy A55', 2024, '6.6 inches', 'Exynos 1480', '8GB', '128GB/256GB', '5000mAh', '50MP + 12MP + 5MP', 'Android 14'),
            ('Tecno', 'Camon 20 Premier', 2023, '6.67 inches', 'Mediatek Dimensity 8050', '8GB', '512GB', '5000mAh', '50MP + 108MP + 2MP', 'Android 13'),
            ('Tecno', 'Spark 20 Pro', 2024, '6.78 inches', 'Mediatek Helio G99', '8GB', '256GB', '5000mAh', '108MP + 2MP + 0.08MP', 'Android 14'),
            ('Tecno', 'Spark 20', 2024, '6.6 inches', 'Mediatek Helio G85', '4GB/8GB', '128GB', '5000mAh', '50MP + 0.08MP', 'Android 14'),
            ('Tecno', 'Pova 5 Pro', 2023, '6.78 inches', 'Mediatek Dimensity 6080', '8GB', '128GB/256GB', '5000mAh', '50MP + 2MP + 0.08MP', 'Android 13'),
            ('Infinix', 'Note 40 Pro', 2024, '6.78 inches', 'Mediatek Dimensity 7020', '8GB', '256GB', '5000mAh', '108MP + 2MP + 2MP', 'Android 14'),
            ('Infinix', 'Zero 30', 2023, '6.78 inches', 'Mediatek Dimensity 8020', '8GB/12GB', '256GB', '5000mAh', '108MP + 13MP + 2MP', 'Android 13'),
            ('Infinix', 'Hot 40 Pro', 2024, '6.78 inches', 'Mediatek Helio G99', '8GB', '128GB/256GB', '5000mAh', '108MP + 2MP + 0.08MP', 'Android 13'),
            ('Apple', 'iPhone 15 Pro Max', 2023, '6.7 inches', 'A17 Pro', '8GB', '256GB/512GB/1TB', '4441mAh', '48MP + 12MP + 12MP', 'iOS 17'),
            ('Apple', 'iPhone 15', 2023, '6.1 inches', 'A16 Bionic', '6GB', '128GB/256GB/512GB', '3349mAh', '48MP + 12MP', 'iOS 17'),
            ('Apple', 'iPhone 14', 2022, '6.1 inches', 'A15 Bionic', '6GB', '128GB/256GB/512GB', '3279mAh', '12MP + 12MP', 'iOS 16'),
            ('Redmi', 'Redmi Note 13 Pro', 2024, '6.67 inches', 'Snapdragon 7s Gen 2', '8GB/12GB', '128GB/256GB/512GB', '5100mAh', '200MP + 8MP + 2MP', 'Android 13'),
            ('Redmi', 'Redmi Note 12', 2023, '6.67 inches', 'Snapdragon 685', '4GB/6GB/8GB', '128GB', '5000mAh', '50MP + 8MP + 2MP', 'Android 13'),
            ('Redmi', 'Redmi 13C', 2023, '6.74 inches', 'Mediatek Helio G85', '4GB/6GB/8GB', '128GB/256GB', '5000mAh', '50MP + 2MP + 0.08MP', 'Android 13'),
            ('Realme', 'Realme 12 Pro', 2024, '6.7 inches', 'Snapdragon 7s Gen 2', '8GB', '128GB/256GB', '5000mAh', '50MP + 8MP + 32MP', 'Android 14'),
            ('Realme', 'Realme C67', 2024, '6.72 inches', 'Snapdragon 685', '4GB/6GB/8GB', '128GB', '5000mAh', '108MP + 2MP', 'Android 14'),
            ('Oppo', 'Oppo Reno 11 Pro', 2024, '6.7 inches', 'Snapdragon 8+ Gen 1', '12GB', '256GB', '4700mAh', '50MP + 8MP + 32MP', 'Android 14'),
            ('Oppo', 'Oppo A79', 2023, '6.72 inches', 'Mediatek Dimensity 6020', '4GB/8GB', '128GB', '5000mAh', '50MP + 2MP', 'Android 13'),
            ('Vivo', 'Vivo V30', 2024, '6.78 inches', 'Snapdragon 7 Gen 3', '8GB/12GB', '256GB/512GB', '5000mAh', '50MP + 50MP', 'Android 14'),
            ('Vivo', 'Vivo Y36', 2023, '6.64 inches', 'Snapdragon 680', '4GB/8GB', '128GB/256GB', '5000mAh', '50MP + 2MP + 2MP', 'Android 13'),
            ('Huawei', 'Huawei P60 Pro', 2023, '6.67 inches', 'Snapdragon 8+ Gen 1', '8GB', '256GB/512GB', '4815mAh', '48MP + 13MP + 48MP', 'HarmonyOS 3.1'),
            ('Huawei', 'Huawei Nova 11', 2023, '6.7 inches', 'Snapdragon 778G', '8GB', '128GB/256GB', '4500mAh', '50MP + 8MP + 2MP', 'HarmonyOS 3'),
            ('Google Pixel', 'Google Pixel 8 Pro', 2023, '6.7 inches', 'Google Tensor G3', '12GB', '128GB/256GB/512GB/1TB', '5050mAh', '50MP + 48MP + 48MP', 'Android 14'),
            ('Google Pixel', 'Google Pixel 8', 2023, '6.2 inches', 'Google Tensor G3', '8GB', '128GB/256GB', '4575mAh', '50MP + 12MP', 'Android 14'),
        ]

        phone_objs = {}
        for pd in phones_data:
            phone, _ = Phone.objects.get_or_create(
                brand=brands[pd[0]],
                model_name=pd[1],
                defaults={
                    'release_year': pd[2],
                    'display_size': pd[3],
                    'processor': pd[4],
                    'ram': pd[5],
                    'storage': pd[6],
                    'battery': pd[7],
                    'camera': pd[8],
                    'os': pd[9],
                }
            )
            phone_objs[pd[1]] = phone
        self.stdout.write(self.style.SUCCESS(f'Created {len(phone_objs)} phones'))

        # Parts data per phone (price, install_cost, stock)
        parts_base = [
            ('Screen', 0, 0, 'in_stock'),
            ('Battery', 0, 0, 'in_stock'),
            ('Charging Port', 0, 0, 'in_stock'),
            ('Back Cover', 0, 0, 'in_stock'),
            ('Front Camera', 0, 0, 'in_stock'),
            ('Rear Camera', 0, 0, 'in_stock'),
            ('Speaker', 0, 0, 'in_stock'),
            ('Microphone', 0, 0, 'in_stock'),
            ('Power Button', 0, 0, 'in_stock'),
            ('Vibrator Motor', 0, 0, 'in_stock'),
        ]

        # Price matrix: phone_name -> [(price, install_cost, stock)]
        price_data = {
            'Galaxy S24 Ultra': [(250000,35000,'in_stock'),(65000,15000,'in_stock'),(35000,12000,'in_stock'),(30000,8000,'in_stock'),(45000,10000,'in_stock'),(85000,15000,'in_stock'),(25000,8000,'in_stock'),(15000,6000,'in_stock'),(12000,5000,'in_stock'),(10000,5000,'in_stock')],
            'Galaxy S24': [(180000,30000,'in_stock'),(55000,12000,'in_stock'),(28000,10000,'in_stock'),(25000,7000,'in_stock'),(38000,10000,'in_stock'),(65000,12000,'in_stock'),(20000,8000,'in_stock'),(12000,5000,'in_stock'),(10000,4000,'in_stock'),(8000,4000,'in_stock')],
            'Galaxy A15': [(85000,20000,'in_stock'),(45000,10000,'in_stock'),(25000,8000,'in_stock'),(20000,5000,'in_stock'),(30000,8000,'in_stock'),(60000,10000,'in_stock'),(18000,6000,'in_stock'),(10000,4000,'in_stock'),(8000,3000,'in_stock'),(7000,3000,'in_stock')],
            'Galaxy A25': [(95000,20000,'in_stock'),(48000,10000,'in_stock'),(25000,8000,'in_stock'),(22000,5000,'in_stock'),(32000,8000,'in_stock'),(65000,10000,'in_stock'),(20000,6000,'in_stock'),(10000,4000,'in_stock'),(8000,3000,'in_stock'),(8000,3000,'in_stock')],
            'Galaxy A55': [(120000,25000,'in_stock'),(50000,10000,'in_stock'),(28000,8000,'in_stock'),(25000,5000,'in_stock'),(35000,8000,'in_stock'),(70000,12000,'in_stock'),(22000,6000,'in_stock'),(12000,4000,'in_stock'),(9000,3000,'in_stock'),(8000,3000,'in_stock')],
            'Camon 20 Premier': [(90000,20000,'in_stock'),(40000,10000,'in_stock'),(22000,8000,'in_stock'),(18000,5000,'in_stock'),(35000,8000,'in_stock'),(55000,10000,'in_stock'),(18000,6000,'in_stock'),(10000,4000,'low_stock'),(8000,3000,'in_stock'),(7000,3000,'in_stock')],
            'Spark 20 Pro': [(75000,18000,'in_stock'),(35000,10000,'in_stock'),(20000,8000,'in_stock'),(15000,5000,'in_stock'),(25000,8000,'in_stock'),(50000,10000,'in_stock'),(15000,6000,'in_stock'),(9000,4000,'in_stock'),(7000,3000,'in_stock'),(6000,3000,'in_stock')],
            'Spark 20': [(65000,18000,'in_stock'),(30000,10000,'in_stock'),(18000,8000,'in_stock'),(12000,5000,'in_stock'),(22000,8000,'in_stock'),(40000,10000,'in_stock'),(12000,6000,'in_stock'),(8000,4000,'in_stock'),(6000,3000,'in_stock'),(5000,3000,'in_stock')],
            'Pova 5 Pro': [(80000,20000,'in_stock'),(38000,10000,'in_stock'),(22000,8000,'in_stock'),(18000,5000,'in_stock'),(28000,8000,'in_stock'),(45000,10000,'in_stock'),(15000,6000,'in_stock'),(9000,4000,'in_stock'),(7000,3000,'in_stock'),(6000,3000,'in_stock')],
            'Note 40 Pro': [(85000,20000,'in_stock'),(38000,10000,'in_stock'),(22000,8000,'in_stock'),(18000,5000,'in_stock'),(30000,8000,'in_stock'),(55000,10000,'in_stock'),(16000,6000,'in_stock'),(10000,4000,'low_stock'),(7000,3000,'in_stock'),(6000,3000,'in_stock')],
            'Zero 30': [(90000,20000,'in_stock'),(40000,10000,'in_stock'),(25000,8000,'in_stock'),(20000,5000,'in_stock'),(35000,8000,'in_stock'),(60000,10000,'in_stock'),(18000,6000,'in_stock'),(10000,4000,'in_stock'),(8000,3000,'in_stock'),(7000,3000,'in_stock')],
            'Hot 40 Pro': [(70000,18000,'in_stock'),(32000,10000,'in_stock'),(18000,8000,'in_stock'),(15000,5000,'in_stock'),(25000,8000,'in_stock'),(45000,10000,'in_stock'),(14000,6000,'in_stock'),(8000,4000,'in_stock'),(6000,3000,'out_of_stock'),(5000,3000,'in_stock')],
            'iPhone 15 Pro Max': [(350000,50000,'in_stock'),(120000,20000,'in_stock'),(60000,15000,'in_stock'),(55000,12000,'in_stock'),(80000,15000,'in_stock'),(150000,20000,'in_stock'),(40000,10000,'in_stock'),(25000,8000,'in_stock'),(20000,5000,'low_stock'),(18000,5000,'in_stock')],
            'iPhone 15': [(280000,45000,'in_stock'),(100000,18000,'in_stock'),(50000,12000,'in_stock'),(45000,10000,'in_stock'),(65000,12000,'in_stock'),(120000,18000,'in_stock'),(35000,10000,'in_stock'),(20000,8000,'in_stock'),(15000,5000,'in_stock'),(15000,4000,'in_stock')],
            'iPhone 14': [(250000,40000,'in_stock'),(90000,18000,'in_stock'),(45000,12000,'in_stock'),(40000,10000,'in_stock'),(55000,12000,'in_stock'),(100000,18000,'in_stock'),(30000,10000,'in_stock'),(18000,8000,'in_stock'),(15000,5000,'in_stock'),(12000,4000,'in_stock')],
            'Redmi Note 13 Pro': [(100000,22000,'in_stock'),(42000,10000,'in_stock'),(25000,8000,'in_stock'),(20000,5000,'in_stock'),(32000,8000,'in_stock'),(65000,12000,'in_stock'),(18000,6000,'in_stock'),(10000,4000,'in_stock'),(8000,3000,'in_stock'),(7000,3000,'in_stock')],
            'Redmi Note 12': [(80000,20000,'in_stock'),(35000,10000,'in_stock'),(20000,8000,'in_stock'),(15000,5000,'in_stock'),(25000,8000,'in_stock'),(50000,10000,'in_stock'),(15000,6000,'in_stock'),(9000,4000,'in_stock'),(7000,3000,'low_stock'),(6000,3000,'in_stock')],
            'Redmi 13C': [(60000,18000,'in_stock'),(28000,10000,'in_stock'),(15000,8000,'in_stock'),(12000,5000,'in_stock'),(20000,8000,'in_stock'),(35000,10000,'in_stock'),(12000,6000,'in_stock'),(7000,4000,'in_stock'),(6000,3000,'in_stock'),(5000,3000,'in_stock')],
            'Realme 12 Pro': [(95000,22000,'in_stock'),(40000,10000,'in_stock'),(22000,8000,'in_stock'),(20000,5000,'in_stock'),(30000,8000,'in_stock'),(58000,10000,'in_stock'),(18000,6000,'in_stock'),(10000,4000,'in_stock'),(8000,3000,'in_stock'),(7000,3000,'in_stock')],
            'Realme C67': [(70000,18000,'in_stock'),(30000,10000,'in_stock'),(18000,8000,'in_stock'),(15000,5000,'in_stock'),(22000,8000,'in_stock'),(45000,10000,'in_stock'),(14000,6000,'in_stock'),(8000,4000,'low_stock'),(6000,3000,'in_stock'),(5000,3000,'in_stock')],
            'Oppo Reno 11 Pro': [(120000,25000,'in_stock'),(45000,10000,'in_stock'),(28000,8000,'in_stock'),(25000,5000,'in_stock'),(38000,8000,'in_stock'),(65000,12000,'in_stock'),(20000,6000,'in_stock'),(12000,4000,'in_stock'),(9000,3000,'in_stock'),(8000,3000,'in_stock')],
            'Oppo A79': [(75000,18000,'in_stock'),(32000,10000,'in_stock'),(20000,8000,'in_stock'),(15000,5000,'in_stock'),(25000,8000,'in_stock'),(42000,10000,'in_stock'),(15000,6000,'in_stock'),(9000,4000,'in_stock'),(7000,3000,'in_stock'),(6000,3000,'in_stock')],
            'Vivo V30': [(110000,22000,'in_stock'),(42000,10000,'in_stock'),(25000,8000,'in_stock'),(22000,5000,'in_stock'),(35000,8000,'in_stock'),(60000,10000,'in_stock'),(18000,6000,'in_stock'),(10000,4000,'in_stock'),(8000,3000,'in_stock'),(7000,3000,'in_stock')],
            'Vivo Y36': [(65000,18000,'in_stock'),(28000,10000,'in_stock'),(18000,8000,'in_stock'),(12000,5000,'in_stock'),(22000,8000,'in_stock'),(38000,10000,'in_stock'),(12000,6000,'in_stock'),(8000,4000,'in_stock'),(6000,3000,'in_stock'),(5000,3000,'in_stock')],
            'Huawei P60 Pro': [(200000,35000,'in_stock'),(60000,15000,'in_stock'),(35000,10000,'in_stock'),(30000,8000,'in_stock'),(45000,10000,'in_stock'),(80000,15000,'in_stock'),(25000,8000,'in_stock'),(15000,5000,'in_stock'),(12000,4000,'in_stock'),(10000,4000,'in_stock')],
            'Huawei Nova 11': [(100000,22000,'in_stock'),(40000,10000,'in_stock'),(22000,8000,'in_stock'),(20000,5000,'in_stock'),(28000,8000,'in_stock'),(50000,10000,'in_stock'),(18000,6000,'in_stock'),(10000,4000,'in_stock'),(8000,3000,'in_stock'),(7000,3000,'in_stock')],
            'Google Pixel 8 Pro': [(220000,35000,'in_stock'),(70000,15000,'in_stock'),(40000,12000,'in_stock'),(35000,8000,'in_stock'),(50000,10000,'in_stock'),(90000,15000,'in_stock'),(30000,8000,'in_stock'),(18000,5000,'in_stock'),(15000,4000,'in_stock'),(12000,4000,'in_stock')],
            'Google Pixel 8': [(180000,30000,'in_stock'),(60000,12000,'in_stock'),(35000,10000,'in_stock'),(30000,8000,'in_stock'),(40000,8000,'in_stock'),(75000,12000,'in_stock'),(25000,8000,'in_stock'),(15000,5000,'in_stock'),(12000,4000,'in_stock'),(10000,4000,'in_stock')],
        }

        parts_names = ['Screen', 'Battery', 'Charging Port', 'Back Cover', 'Front Camera', 'Rear Camera', 'Speaker', 'Microphone', 'Power Button', 'Vibrator Motor']
        total_parts = 0
        for phone_name, phone_obj in phone_objs.items():
            prices = price_data.get(phone_name, [])
            for i, pn in enumerate(parts_names):
                if i < len(prices):
                    p, ic, st = prices[i]
                    SparePart.objects.get_or_create(
                        phone=phone_obj,
                        part_name=pn,
                        defaults={'price': p, 'installation_cost': ic, 'stock_status': st}
                    )
                    total_parts += 1

        self.stdout.write(self.style.SUCCESS(f'Created {total_parts} spare parts'))

        # Link all spare parts to a seller
        seller, _ = Seller.objects.get_or_create(
            name='Smart Tech.tz',
            defaults={
                'phone': '0625293720',
                'email': 'smartTech@gmail.com',
                'address': 'Dar es Salaam',
                'latitude': '-6.792400',
                'longitude': '39.208300',
            }
        )
        linked = SparePart.objects.filter(seller__isnull=True).update(seller=seller)
        self.stdout.write(self.style.SUCCESS(f'Linked {linked} spare parts to seller "{seller.name}"'))

        self.stdout.write(self.style.SUCCESS('Database seeded successfully!'))
