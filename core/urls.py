from django.urls import path
from . import views

urlpatterns = [
    path('', views.explore_view, name='explore'),
    path('home/', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('search/', views.search_view, name='search'),
    path('results/', views.results_view, name='results'),
    path('phone/<int:phone_id>/', views.phone_detail_view, name='phone_detail'),
    path('part/<int:part_id>/', views.part_detail_view, name='part_detail'),
    path('dashboard/', views.user_dashboard_view, name='user_dashboard'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('favorite/<int:phone_id>/', views.toggle_favorite_view, name='toggle_favorite'),
    # Admin
    path('admin/', views.admin_dashboard_view, name='admin_dashboard'),
    path('admin/brands/', views.admin_brands_view, name='admin_brands'),
    path('admin/phones/', views.admin_phones_view, name='admin_phones'),
    path('admin/parts/', views.admin_parts_view, name='admin_parts'),
    path('admin/users/', views.admin_users_view, name='admin_users'),
    # API
    path('api/search/', views.api_search, name='api_search'),
    path('api/suggestions/', views.api_search_suggestions, name='api_suggestions'),
    path('api/phones/<int:phone_id>/', views.api_phone_detail, name='api_phone_detail'),
    path('api/brands/', views.api_brands, name='api_brands'),
    path('api/brands/<int:brand_id>/phones/', views.api_phones_by_brand, name='api_phones_by_brand'),
]
