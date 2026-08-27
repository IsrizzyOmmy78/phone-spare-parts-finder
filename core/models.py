from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin


class UserManager(BaseUserManager):
    def _create_user(self, email, full_name, password, **extra_fields):
        if not email:
            raise ValueError('Email is required')
        email = self.normalize_email(email)
        user = self.model(email=email, full_name=full_name, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, username=None, email=None, full_name=None, password=None, **extra_fields):
        if not email and username:
            email = username
        if not full_name:
            full_name = (email or '').split('@')[0]
        return self._create_user(email, full_name, password, **extra_fields)

    def create_superuser(self, username=None, email=None, full_name=None, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'admin')
        if not email and username:
            email = username
        if not full_name:
            full_name = (email or '').split('@')[0]
        return self._create_user(email, full_name, password, **extra_fields)

    def get_by_natural_key(self, email):
        return self.get(email=email)


class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = (('admin', 'Admin'), ('user', 'User'))
    full_name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        related_name='core_user_set',
        related_query_name='core_user',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        related_name='core_user_set',
        related_query_name='core_user',
    )

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    class Meta:
        db_table = 'users'

    def __str__(self):
        return self.full_name

    @property
    def is_admin(self):
        return self.role == 'admin'


class Brand(models.Model):
    brand_name = models.CharField(max_length=100, unique=True)

    class Meta:
        db_table = 'brands'
        ordering = ['brand_name']

    def __str__(self):
        return self.brand_name


class Phone(models.Model):
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name='phones')
    model_name = models.CharField(max_length=200)
    image = models.ImageField(upload_to='phones/', blank=True, default='')
    release_year = models.IntegerField(null=True, blank=True)
    display_size = models.CharField(max_length=50, blank=True, default='')
    processor = models.CharField(max_length=100, blank=True, default='')
    ram = models.CharField(max_length=50, blank=True, default='')
    storage = models.CharField(max_length=100, blank=True, default='')
    battery = models.CharField(max_length=50, blank=True, default='')
    camera = models.CharField(max_length=200, blank=True, default='')
    os = models.CharField(max_length=100, blank=True, default='')

    class Meta:
        db_table = 'phones'
        ordering = ['brand__brand_name', 'model_name']
        unique_together = ['brand', 'model_name']

    def __str__(self):
        return f"{self.brand.brand_name} {self.model_name}"


class SparePart(models.Model):
    STOCK_CHOICES = (
        ('in_stock', 'In Stock'),
        ('out_of_stock', 'Out of Stock'),
        ('low_stock', 'Low Stock'),
    )
    phone = models.ForeignKey(Phone, on_delete=models.CASCADE, related_name='spare_parts')
    part_name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    installation_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    stock_status = models.CharField(max_length=20, choices=STOCK_CHOICES, default='in_stock')
    seller = models.ForeignKey('Seller', on_delete=models.SET_NULL, null=True, blank=True, related_name='spare_parts')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'spare_parts'
        unique_together = ['phone', 'part_name']

    def __str__(self):
        return f"{self.part_name} - {self.phone}"

    @property
    def total_cost(self):
        return self.price + self.installation_cost


class Seller(models.Model):
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=50)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=300)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, default=-6.792400)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, default=39.208300)

    class Meta:
        db_table = 'sellers'

    def __str__(self):
        return self.name


class SearchHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    phone_model = models.CharField(max_length=200, blank=True, default='')
    part_name = models.CharField(max_length=100, blank=True, default='')
    searched_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'search_history'
        ordering = ['-searched_at']

    def __str__(self):
        return f"{self.phone_model} - {self.part_name}"


class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    phone = models.ForeignKey(Phone, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'favorites'
        unique_together = ['user', 'phone']

    def __str__(self):
        return f"{self.user} - {self.phone}"


class ContactMessage(models.Model):
    SUBJECT_CHOICES = (
        ('general', 'General Inquiry'),
        ('technical', 'Technical Support'),
        ('feedback', 'Feedback'),
        ('partnership', 'Partnership'),
    )
    name = models.CharField(max_length=200)
    email = models.EmailField()
    subject = models.CharField(max_length=20, choices=SUBJECT_CHOICES)
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'contact_messages'
        ordering = ['-sent_at']

    def __str__(self):
        return f"{self.name} - {self.get_subject_display()}"
