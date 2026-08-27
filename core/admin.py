from django.contrib import admin
from .models import User, Brand, Phone, SparePart, SearchHistory, Favorite, ContactMessage, Seller

admin.site.register(User)
admin.site.register(Brand)
admin.site.register(Phone)
admin.site.register(SparePart)
admin.site.register(SearchHistory)
admin.site.register(Favorite)
admin.site.register(ContactMessage)
admin.site.register(Seller)
