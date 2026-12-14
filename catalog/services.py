from django.core.cache import cache

from config.settings import CACHE_ENABLED
from catalog.models import Product

def get_product_from_cache():
    """Получаем данные по продуктам из кэша, если кэш пуст, получаем из бд"""
    if not(CACHE_ENABLED):
        return Product.objects.all()
    key = "product_list"
    products = cache.get(key)
    if products is not None:
        return products
    products = Product.objects.all()
    cache.set(key, products)
    return products


def get_products_by_category(category_id):
    """Возвращает список всех продуктов в указанной категории (с кэшированием)"""
    if not CACHE_ENABLED:
        return Product.objects.filter(category_id=category_id)
    key = f"products_category_{category_id}"
    products = cache.get(key)
    if products is not None:
        return products
    products = Product.objects.filter(category_id=category_id)
    cache.set(key, products)
    return products