from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from django.contrib.auth import logout
from django.http import JsonResponse
from .models import Product, Category


# Хелперы
def get_cart_count(request):
    cart = request.session.get('cart', {})
    return sum(cart.values())


def get_favorites(request):
    return request.session.get('favorites', [])


def get_favorites_count(request):
    return len(get_favorites(request))


# 1. Главная страница
def index(request):
    categories = Category.objects.all()
    query = request.GET.get('q')

    if query:
        products = Product.objects.filter(
            Q(title__icontains=query) | Q(author__icontains=query)
        )
    else:
        products = Product.objects.all()

    context = {
        'products': products,
        'categories': categories,
        'cart_count': get_cart_count(request),
        'favorites': get_favorites(request),
        'favorites_count': get_favorites_count(request),
    }
    return render(request, 'store/index.html', context)


# 2. Добавление в корзину
def cart_add(request, product_id):
    cart = request.session.get('cart', {})
    str_id = str(product_id)

    cart[str_id] = cart.get(str_id, 0) + 1

    request.session['cart'] = cart
    request.session.modified = True

    # Для AJAX-запроса возвращаем количество в корзине
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'cart_count': get_cart_count(request)
        })

    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    return redirect('index')


# 3. Страница корзины
def cart_detail(request):
    categories = Category.objects.all()
    cart = request.session.get('cart', {})

    cart_items = []
    total_price = 0

    for product_id, quantity in cart.items():
        try:
            product = Product.objects.get(id=product_id)
            # Учитываем скидку
            item_price = product.get_discounted_price
            item_total = item_price * quantity
            total_price += item_total

            cart_items.append({
                'product': product,
                'quantity': quantity,
                'item_price': item_price,
                'total_price': item_total,
            })
        except Product.DoesNotExist:
            continue

    context = {
        'categories': categories,
        'cart_items': cart_items,
        'total_price': total_price,
        'cart_count': get_cart_count(request),
        'favorites': get_favorites(request),
        'favorites_count': get_favorites_count(request),
    }
    return render(request, 'store/cart.html', context)


# 4. Удаление из корзины
def cart_remove(request, product_id):
    cart = request.session.get('cart', {})
    str_id = str(product_id)

    if str_id in cart:
        del cart[str_id]
        request.session['cart'] = cart
        request.session.modified = True

    return redirect('cart_detail')


# 5. Переключатель Избранного (Белое <-> Красное)
def toggle_favorite(request, product_id):
    favorites = request.session.get('favorites', [])

    if product_id in favorites:
        favorites.remove(product_id)
        is_favorite = False
    else:
        favorites.append(product_id)
        is_favorite = True

    request.session['favorites'] = favorites
    request.session.modified = True

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'is_favorite': is_favorite,
            'favorites_count': get_favorites_count(request)
        })

    return redirect(request.META.get('HTTP_REFERER', 'index'))


# 6. Категории
def category_detail(request, slug):
    categories = Category.objects.all()
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category)

    context = {
        'category': category,
        'products': products,
        'categories': categories,
        'cart_count': get_cart_count(request),
        'favorites': get_favorites(request),
        'favorites_count': get_favorites_count(request),
    }
    return render(request, 'store/category.html', context)


# 7. Страница книги
def product_detail(request, slug):
    categories = Category.objects.all()
    product = get_object_or_404(Product, slug=slug)

    context = {
        'product': product,
        'categories': categories,
        'cart_count': get_cart_count(request),
        'favorites': get_favorites(request),
        'favorites_count': get_favorites_count(request),
    }
    return render(request, 'store/product_detail.html', context)


# 8. Список Избранного
def favorites_list(request):
    categories = Category.objects.all()
    fav_ids = get_favorites(request)
    products = Product.objects.filter(id__in=fav_ids)

    context = {
        'categories': categories,
        'products': products,
        'cart_count': get_cart_count(request),
        'favorites': fav_ids,
        'favorites_count': get_favorites_count(request),
    }
    return render(request, 'store/favorites.html', context)


# 9. Авторизация
def login_view(request):
    return render(request, 'store/login.html')

def register_view(request):
    return render(request, 'store/register.html')

def logout_view(request):
    logout(request)
    return redirect('index')