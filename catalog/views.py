from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView

from catalog.models import Product, Category
from catalog.forms import ProductForm, ProductModeratorForm, CategoryForm
from catalog.services import get_product_from_cache, get_products_by_category


class ContactsView(TemplateView):
    """Страница контактов"""
    template_name = 'catalog/contacts.html'


class CategoryListView(ListView):
    """Список всех категорий (общедоступный)"""
    model = Category
    context_object_name = 'categories'


class ProductListView(ListView):
    """Задание 4: Общий список всех товаров (с низкоуровневым кешированием)"""
    model = Product
    context_object_name = 'products'

    def get_queryset(self):
        return get_product_from_cache()


class CategoryProductListView(ListView):
    """Задание 3: Отдельное представление для списка товаров в указанной категории"""
    model = Product
    template_name = 'catalog/category_products.html'
    context_object_name = 'products'

    def get_queryset(self):
        category_pk = self.kwargs.get('pk')
        return get_products_by_category(category_pk)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        category_pk = self.kwargs.get('pk')
        context['category'] = get_object_or_404(Category, pk=category_pk)
        return context


class ProductDetailView(LoginRequiredMixin, DetailView):
    """Страница одного товара (только для авторизованных)"""
    model = Product


class ProductCreateView(LoginRequiredMixin, CreateView):
    """Создание товара (только для авторизованных)"""
    model = Product
    form_class = ProductForm
    success_url = reverse_lazy('catalog:category_list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class ProductUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Редактирование товара (только для авторизованных)"""
    model = Product
    form_class = ProductForm

    def test_func(self):
        product = self.get_object()
        user = self.request.user
        return user == product.owner or user.has_perm('catalog.can_unpublish_product')

    def get_form_class(self):
        user = self.request.user
        product = self.get_object()
        if user == product.owner:
            return ProductForm
        if user.has_perm('catalog.can_unpublish_product'):
            return ProductModeratorForm
        raise PermissionDenied

    def get_success_url(self):
        return reverse('catalog:product_detail', args=[self.object.pk])


class ProductDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Удаление товара (только для авторизованных)"""
    model = Product
    success_url = reverse_lazy('catalog:category_list')

    def test_func(self):
        product = self.get_object()
        user = self.request.user
        return user == product.owner or user.has_perm('catalog.delete_product')


class ProductUnpublishView(LoginRequiredMixin, View):
    """Быстрая отмена публикации продукта модератором"""
    def post(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        if not request.user.has_perm('catalog.can_unpublish_product'):
            raise PermissionDenied
        product.is_published = False
        product.save()
        return redirect('catalog:product_detail', pk=product.pk)
