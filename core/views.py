import json
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.core.mail import send_mail
from django.http import JsonResponse
from django.db.models import Q, Count
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import Brand, Phone, SparePart, User, SearchHistory, Favorite, ContactMessage, Seller
from .forms import RegisterForm, LoginForm


def home(request):
    brands = Brand.objects.all()
    brand_phone_counts = {}
    for brand in brands:
        brand_phone_counts[brand.id] = brand.phones.count()
    featured_phones = Phone.objects.select_related('brand').order_by('-release_year')[:6]
    return render(request, 'index.html', {
        'brands': brands,
        'brand_phone_counts': brand_phone_counts,
        'featured_phones': featured_phones,
    })


def explore_view(request):
    brand_filter = request.GET.get('brand', '')
    brands = Brand.objects.annotate(phone_count=Count('phones'))
    phones = Phone.objects.select_related('brand').prefetch_related('spare_parts').all()
    if brand_filter:
        phones = phones.filter(brand_id=brand_filter)
    phones_by_brand = {}
    for phone in phones:
        bname = phone.brand.brand_name
        if bname not in phones_by_brand:
            phones_by_brand[bname] = []
        phones_by_brand[bname].append(phone)
    return render(request, 'explore.html', {
        'phones_by_brand': phones_by_brand,
        'brands': brands,
        'brand_filter': brand_filter,
    })


def register_view(request):
    if request.user.is_authenticated:
        return redirect('search')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('search')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('search')
    error = None
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request, email=email, password=password)
            if user:
                login(request, user)
                if user.is_admin:
                    return redirect('admin_dashboard')
                return redirect('search')
            error = 'Invalid email or password'
    else:
        form = LoginForm()
    return render(request, 'login.html', {'form': form, 'error': error})


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def search_view(request):
    brands = Brand.objects.all()
    return render(request, 'search.html', {'brands': brands})


@login_required
def results_view(request):
    query = request.GET.get('q', '').strip()
    brand_id = request.GET.get('brand', '')
    part_filter = request.GET.get('part', '').strip()

    results = []
    if query or brand_id:
        phones = Phone.objects.select_related('brand').all()
        if query:
            phones = phones.filter(
                Q(model_name__icontains=query) | Q(brand__brand_name__icontains=query)
            )
        if brand_id:
            phones = phones.filter(brand_id=brand_id)

        for phone in phones[:50]:
            parts = phone.spare_parts.all()
            if part_filter:
                parts = parts.filter(part_name__icontains=part_filter)
            if parts.exists():
                results.append({'phone': phone, 'parts': parts})

        if request.user.is_authenticated and query:
            SearchHistory.objects.create(
                user=request.user,
                phone_model=query,
                part_name=part_filter,
            )

    brands = Brand.objects.all()
    return render(request, 'results.html', {
        'query': query,
        'brand_id': brand_id,
        'part_filter': part_filter,
        'results': results,
        'brands': brands,
    })


@login_required
def phone_detail_view(request, phone_id):
    phone = get_object_or_404(Phone.objects.select_related('brand'), id=phone_id)
    parts = phone.spare_parts.all().order_by('part_name')
    is_favorited = False
    if request.user.is_authenticated:
        is_favorited = Favorite.objects.filter(user=request.user, phone=phone).exists()
    return render(request, 'phone_details.html', {
        'phone': phone,
        'parts': parts,
        'is_favorited': is_favorited,
    })


def part_detail_view(request, part_id):
    part = get_object_or_404(SparePart.objects.select_related('phone', 'phone__brand', 'seller'), id=part_id)
    seller = part.seller
    if seller is None:
        seller = Seller.objects.first()
    mapbox_token = getattr(settings, 'MAPBOX_ACCESS_TOKEN', '')
    return render(request, 'part_seller.html', {
        'part': part,
        'seller': seller,
        'mapbox_token': mapbox_token,
    })


@login_required
def user_dashboard_view(request):
    user = request.user
    search_history = SearchHistory.objects.filter(user=user)[:20]
    favorites = Favorite.objects.filter(user=user).select_related('phone', 'phone__brand')
    return render(request, 'user_dashboard.html', {
        'search_history': search_history,
        'favorites': favorites,
    })


def about_view(request):
    return render(request, 'about.html')


def contact_view(request):
    sent = False
    error = False
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()

        if name and email and subject and message:
            ContactMessage.objects.create(
                name=name,
                email=email,
                subject=subject,
                message=message,
            )

            recipient = getattr(settings, 'CONTACT_RECIPIENT_EMAIL', None)
            recipients = set()
            if recipient:
                recipients.add(recipient)
            for admin in User.objects.filter(is_superuser=True).values_list('email', flat=True):
                if admin:
                    recipients.add(admin)
            try:
                send_mail(
                    subject=f"Contact Us: {name} ({subject})",
                    message=(
                        f"Name: {name}\n"
                        f"Email: {email}\n"
                        f"Subject: {subject}\n\n"
                        f"Message:\n{message}"
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=list(recipients) if recipients else [],
                )
                sent = True
            except Exception:
                error = True
        else:
            error = True

    return render(request, 'contact.html', {'sent': sent, 'error': error})


@login_required
@require_http_methods(["POST"])
def toggle_favorite_view(request, phone_id):
    phone = get_object_or_404(Phone, id=phone_id)
    fav, created = Favorite.objects.get_or_create(user=request.user, phone=phone)
    if not created:
        fav.delete()
        return JsonResponse({'status': 'removed', 'favorited': False})
    return JsonResponse({'status': 'added', 'favorited': True})


@staff_member_required
def admin_dashboard_view(request):
    stats = {
        'brands': Brand.objects.count(),
        'phones': Phone.objects.count(),
        'parts': SparePart.objects.count(),
        'users': User.objects.count(),
        'low_stock': SparePart.objects.exclude(stock_status='in_stock').count(),
        'total_searches': SearchHistory.objects.count(),
    }
    recent_searches = SearchHistory.objects.select_related('user')[:10]
    return render(request, 'admin/dashboard.html', {
        'stats': stats,
        'recent_searches': recent_searches,
    })


@staff_member_required
def admin_brands_view(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'create':
            name = request.POST.get('brand_name', '').strip()
            if name:
                Brand.objects.get_or_create(brand_name=name)
        elif action == 'update':
            brand_id = request.POST.get('brand_id')
            name = request.POST.get('brand_name', '').strip()
            if brand_id and name:
                brand = get_object_or_404(Brand, id=brand_id)
                brand.brand_name = name
                brand.save()
        elif action == 'delete':
            brand_id = request.POST.get('brand_id')
            if brand_id:
                Brand.objects.filter(id=brand_id).delete()
    brands = Brand.objects.annotate(phone_count=Count('phones'))
    return render(request, 'admin/manage_brands.html', {'brands': brands})


@staff_member_required
def admin_phones_view(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'create':
            brand_id = request.POST.get('brand_id')
            model_name = request.POST.get('model_name', '').strip()
            if brand_id and model_name:
                Phone.objects.get_or_create(
                    brand_id=brand_id,
                    model_name=model_name,
                    defaults={
                        'release_year': request.POST.get('release_year') or None,
                        'display_size': request.POST.get('display_size', ''),
                        'processor': request.POST.get('processor', ''),
                        'ram': request.POST.get('ram', ''),
                        'storage': request.POST.get('storage', ''),
                        'battery': request.POST.get('battery', ''),
                        'camera': request.POST.get('camera', ''),
                        'os': request.POST.get('os', ''),
                    }
                )
        elif action == 'update':
            phone_id = request.POST.get('phone_id')
            if phone_id:
                phone = get_object_or_404(Phone, id=phone_id)
                phone.brand_id = request.POST.get('brand_id', phone.brand_id)
                phone.model_name = request.POST.get('model_name', phone.model_name)
                phone.release_year = request.POST.get('release_year') or phone.release_year
                phone.display_size = request.POST.get('display_size', phone.display_size)
                phone.processor = request.POST.get('processor', phone.processor)
                phone.ram = request.POST.get('ram', phone.ram)
                phone.storage = request.POST.get('storage', phone.storage)
                phone.battery = request.POST.get('battery', phone.battery)
                phone.camera = request.POST.get('camera', phone.camera)
                phone.os = request.POST.get('os', phone.os)
                phone.save()
        elif action == 'delete':
            phone_id = request.POST.get('phone_id')
            if phone_id:
                Phone.objects.filter(id=phone_id).delete()

    phones = Phone.objects.select_related('brand').all()
    brands = Brand.objects.all()
    return render(request, 'admin/manage_phones.html', {
        'phones': phones,
        'brands': brands,
    })


@staff_member_required
def admin_parts_view(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'create':
            phone_id = request.POST.get('phone_id')
            part_name = request.POST.get('part_name', '').strip()
            price = request.POST.get('price', 0)
            installation_cost = request.POST.get('installation_cost', 0)
            stock_status = request.POST.get('stock_status', 'in_stock')
            if phone_id and part_name and price:
                SparePart.objects.get_or_create(
                    phone_id=phone_id,
                    part_name=part_name,
                    defaults={
                        'price': price,
                        'installation_cost': installation_cost or 0,
                        'stock_status': stock_status,
                    }
                )
        elif action == 'update':
            part_id = request.POST.get('part_id')
            if part_id:
                part = get_object_or_404(SparePart, id=part_id)
                part.part_name = request.POST.get('part_name', part.part_name)
                part.price = request.POST.get('price', part.price)
                part.installation_cost = request.POST.get('installation_cost', part.installation_cost)
                part.stock_status = request.POST.get('stock_status', part.stock_status)
                part.save()
        elif action == 'delete':
            part_id = request.POST.get('part_id')
            if part_id:
                SparePart.objects.filter(id=part_id).delete()

    parts = SparePart.objects.select_related('phone', 'phone__brand').all()
    phones = Phone.objects.select_related('brand').all()
    return render(request, 'admin/manage_parts.html', {
        'parts': parts,
        'phones': phones,
    })


@staff_member_required
def admin_users_view(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'update_role':
            user_id = request.POST.get('user_id')
            role = request.POST.get('role')
            if user_id and role:
                user = get_object_or_404(User, id=user_id)
                user.role = role
                user.is_staff = (role == 'admin')
                user.save()
        elif action == 'delete':
            user_id = request.POST.get('user_id')
            if user_id:
                User.objects.filter(id=user_id).delete()

    users = User.objects.all().order_by('-date_joined')
    return render(request, 'admin/manage_users.html', {'users': users})


# ========== JSON API ENDPOINTS ==========

@csrf_exempt
def api_search(request):
    query = request.GET.get('q', '').strip()
    part = request.GET.get('part', '').strip()
    if not query:
        return JsonResponse({'results': []})

    phones = Phone.objects.select_related('brand').filter(
        Q(model_name__icontains=query) | Q(brand__brand_name__icontains=query)
    )[:20]

    results = []
    for phone in phones:
        parts = phone.spare_parts.all()
        if part:
            parts = parts.filter(part_name__icontains=part)
        results.append({
            'phone_id': phone.id,
            'brand': phone.brand.brand_name,
            'model': phone.model_name,
            'parts': [{
                'id': p.id,
                'name': p.part_name,
                'price': float(p.price),
                'installation_cost': float(p.installation_cost),
                'total_cost': float(p.total_cost),
                'stock_status': p.stock_status,
            } for p in parts]
        })

    return JsonResponse({'results': results})


@csrf_exempt
def api_search_suggestions(request):
    query = request.GET.get('q', '').strip()
    if not query or len(query) < 2:
        return JsonResponse({'suggestions': []})

    phones = Phone.objects.select_related('brand').filter(
        Q(model_name__icontains=query) | Q(brand__brand_name__icontains=query)
    )[:8]

    suggestions = [{
        'id': p.id,
        'text': f"{p.brand.brand_name} {p.model_name}",
        'brand': p.brand.brand_name,
        'model': p.model_name,
    } for p in phones]

    return JsonResponse({'suggestions': suggestions})


@csrf_exempt
def api_phone_detail(request, phone_id):
    try:
        phone = Phone.objects.select_related('brand').get(id=phone_id)
    except Phone.DoesNotExist:
        return JsonResponse({'error': 'Phone not found'}, status=404)

    parts = phone.spare_parts.all().order_by('part_name')
    return JsonResponse({
        'phone': {
            'id': phone.id,
            'brand': phone.brand.brand_name,
            'model': phone.model_name,
            'release_year': phone.release_year,
            'display_size': phone.display_size,
            'processor': phone.processor,
            'ram': phone.ram,
            'storage': phone.storage,
            'battery': phone.battery,
            'camera': phone.camera,
            'os': phone.os,
        },
        'parts': [{
            'id': p.id,
            'name': p.part_name,
            'price': float(p.price),
            'installation_cost': float(p.installation_cost),
            'total_cost': float(p.total_cost),
            'stock_status': p.stock_status,
        } for p in parts]
    })


@csrf_exempt
def api_brands(request):
    brands = Brand.objects.annotate(phone_count=Count('phones'))
    return JsonResponse({
        'brands': [{
            'id': b.id,
            'name': b.brand_name,
            'phone_count': b.phone_count,
        } for b in brands]
    })


@csrf_exempt
def api_phones_by_brand(request, brand_id):
    phones = Phone.objects.filter(brand_id=brand_id).select_related('brand')
    return JsonResponse({
        'phones': [{
            'id': p.id,
            'brand': p.brand.brand_name,
            'model': p.model_name,
            'release_year': p.release_year,
        } for p in phones]
    })
