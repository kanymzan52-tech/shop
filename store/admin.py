from django.contrib import admin
from .models import Category, Product

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}  # Slug заполняется автоматически при вводе названия

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'category', 'price', 'stock', 'is_available', 'created_at']
    list_filter = ['is_available', 'category', 'created_at']
    list_editable = ['price', 'stock', 'is_available']  # Можно менять цену и наличие прямо из списка
    search_fields = ['title', 'author', 'description']
    prepopulated_fields = {'slug': ('title',)}  # Slug генерируется из названия книги