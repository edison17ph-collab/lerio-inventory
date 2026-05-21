from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Product, Category, Sale, StockIn, Supplier, UserProfile
from django.db.models import Q, Sum
from django.core.paginator import Paginator
from django.db import transaction

ADMIN_ACCESS_CODE = 'mosbakgwapo123'


def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_superuser or request.user.is_staff:
            return redirect('/dashboard/')
        return redirect('/employee/dashboard/')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        login_role = request.POST.get('login_role', 'employee')
        admin_code = request.POST.get('admin_code', '')

        user = authenticate(request, username=username, password=password)

        if user is None:
            messages.error(request, 'Invalid username or password.')
            return render(request, 'auth/Login.html')

        if login_role == 'admin':
            if admin_code != ADMIN_ACCESS_CODE:
                messages.error(request, 'Invalid admin access code.')
                return render(request, 'auth/Login.html')
            if not user.is_staff and not user.is_superuser:
                messages.error(request, 'This account does not have admin privileges.')
                return render(request, 'auth/Login.html')
            login(request, user)
            return redirect('/dashboard/')

        if user.is_staff or user.is_superuser:
            messages.error(request, 'Admin accounts must sign in using the Admin role.')
            return render(request, 'auth/Login.html')

        login(request, user)
        return redirect('/employee/dashboard/')

    return render(request, 'auth/Login.html')


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()

        if not username:
            messages.error(request, 'Username is required.')
            return redirect('/login/')
        if not password1:
            messages.error(request, 'Password is required.')
            return redirect('/login/')
        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
            return redirect('/login/')
        if len(password1) < 6:
            messages.error(request, 'Password must be at least 6 characters.')
            return redirect('/login/')
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
            return redirect('/login/')

        user = User.objects.create_user(
            username=username,
            password=password1,
            first_name=first_name,
            last_name=last_name,
            email=email,
            is_staff=False,
            is_superuser=False
        )

        UserProfile.objects.create(user=user, role='employee')

        messages.success(request, 'Account created successfully! You can now sign in.')
        return redirect('/login/')

    return redirect('/login/')


def logout_view(request):
    logout(request)
    return redirect('/login/')


@login_required(login_url='/login/')
def admin_dashboard(request):
    if not request.user.is_staff and not request.user.is_superuser:
        return redirect('/employee/dashboard/')
    recent_sales = Sale.objects.select_related('product', 'sold_by').order_by('-date_sold')[:5]
    recent_stocks = StockIn.objects.select_related('product', 'supplier').order_by('-date')[:5]
    return render(request, 'auth/AdminDashboard.html', {
        'recent_sales': recent_sales,
        'recent_stocks': recent_stocks,
    })


@login_required(login_url='/login/')
def employee_dashboard(request):
    if request.user.is_staff or request.user.is_superuser:
        return redirect('/dashboard/')
    recent_sales = Sale.objects.select_related('product', 'sold_by').order_by('-date_sold')[:5]
    recent_stocks = StockIn.objects.select_related('product', 'supplier').order_by('-date')[:5]
    return render(request, 'auth/EmployeeDashboard.html', {
        'recent_sales': recent_sales,
        'recent_stocks': recent_stocks,
    })


@login_required(login_url='/login/')
def product_list(request):
    if not request.user.is_staff:
        return redirect('/employee/dashboard/')

    q = request.GET.get('q', '').strip()
    products = Product.objects.select_related('category').all()

    if q:
        products = products.filter(
            Q(name__icontains=q) | Q(category__name__icontains=q)
        )

    paginator = Paginator(products, 10)
    products = paginator.get_page(request.GET.get('page'))

    return render(request, 'product/ProductList.html', {'products': products})


@login_required(login_url='/login/')
def add_product(request):
    if not request.user.is_staff:
        return redirect('/employee/dashboard/')

    categories = Category.objects.all()

    if request.method == 'POST':
        name = request.POST.get('name')
        category_id = request.POST.get('category')
        quantity = request.POST.get('quantity')
        buying_price = request.POST.get('buying_price')
        selling_price = request.POST.get('selling_price')
        image = request.FILES.get('image')

        if not all([name, category_id, quantity, buying_price, selling_price, image]):
            messages.error(request, 'All fields are required')
            return render(request, 'product/AddProduct.html', {'categories': categories})

        Product.objects.create(
            name=name,
            category_id=int(category_id),
            quantity=int(quantity),
            buying_price=buying_price,
            selling_price=selling_price,
            image=image
        )

        messages.success(request, 'Product added successfully')
        return redirect('/product/list/')

    return render(request, 'product/AddProduct.html', {'categories': categories})


@login_required(login_url='/login/')
def edit_product(request, productId):
    if not request.user.is_staff:
        return redirect('/employee/dashboard/')

    product = get_object_or_404(Product, id=productId)
    categories = Category.objects.all()

    if request.method == 'POST':
        product.name = request.POST.get('name')
        product.category_id = request.POST.get('category')
        product.quantity = request.POST.get('quantity')
        product.buying_price = request.POST.get('buying_price')
        product.selling_price = request.POST.get('selling_price')

        image = request.FILES.get('image')
        if image:
            product.image = image

        product.save()
        messages.success(request, 'Product updated successfully')
        return redirect('/product/list/')

    return render(request, 'product/EditProduct.html', {
        'product': product,
        'categories': categories
    })


@login_required(login_url='/login/')
def delete_product(request, productId):
    if not request.user.is_staff:
        return redirect('/employee/dashboard/')

    product = get_object_or_404(Product, id=productId)

    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted successfully')
        return redirect('/product/list/')

    return render(request, 'product/DeleteProduct.html', {'product': product})


@login_required(login_url='/login/')
def category_list(request):
    if not request.user.is_staff:
        return redirect('/employee/dashboard/')

    categories = Category.objects.all()
    return render(request, 'category/CategoryList.html', {'categories': categories})


@login_required(login_url='/login/')
def add_category(request):
    if not request.user.is_staff:
        return redirect('/employee/dashboard/')

    if request.method == 'POST':
        name = request.POST.get('name')

        if not name:
            messages.error(request, 'Category name is required')
            return render(request, 'category/AddCategory.html')

        Category.objects.create(name=name)
        messages.success(request, 'Category added successfully')
        return redirect('/category/list/')

    return render(request, 'category/AddCategory.html')


@login_required(login_url='/login/')
def edit_category(request, categoryId):
    if not request.user.is_staff:
        return redirect('/employee/dashboard/')

    category = get_object_or_404(Category, id=categoryId)

    if request.method == 'POST':
        name = request.POST.get('name')

        if not name:
            messages.error(request, 'Category name is required')
            return render(request, 'category/EditCategory.html', {'category': category})

        category.name = name
        category.save()
        messages.success(request, 'Category updated successfully')
        return redirect('/category/list/')

    return render(request, 'category/EditCategory.html', {'category': category})


@login_required(login_url='/login/')
def delete_category(request, categoryId):
    if not request.user.is_staff:
        return redirect('/employee/dashboard/')

    category = get_object_or_404(Category, id=categoryId)

    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Category deleted successfully')
        return redirect('/category/list/')

    return render(request, 'category/DeleteCategory.html', {'category': category})


@login_required(login_url='/login/')
def sale_list(request):
    sales = Sale.objects.select_related('product', 'sold_by').all().order_by('-date_sold')

    if request.user.is_staff:
        return render(request, 'sale/SaleList.html', {'sales': sales})

    return render(request, 'sale/SaleListEmployee.html', {'sales': sales})


@login_required(login_url='/login/')
def add_sale(request):
    products = Product.objects.filter(quantity__gt=0).select_related('category')
    template = 'sale/AddSale.html' if request.user.is_staff else 'sale/AddSaleEmployee.html'

    if request.method == 'POST':
        product_ids = request.POST.getlist('product')
        quantities = request.POST.getlist('quantity_sold')

        if not product_ids or not quantities:
            messages.error(request, 'No items submitted.')
            return render(request, template, {'products': products})

        sale_items = []
        errors = []

        for pid, qty_str in zip(product_ids, quantities):
            try:
                qty = int(qty_str)
            except (ValueError, TypeError):
                continue

            if qty < 1:
                continue

            try:
                product = Product.objects.get(id=pid)
            except Product.DoesNotExist:
                errors.append(f'Product ID {pid} not found.')
                continue

            if qty > product.quantity:
                errors.append(f'Not enough stock for "{product.name}". Only {product.quantity} left.')
                continue

            sale_items.append((product, qty))

        if errors:
            for e in errors:
                messages.error(request, e)
            return render(request, template, {'products': products})

        if not sale_items:
            messages.error(request, 'No valid items to process.')
            return render(request, template, {'products': products})

        try:
            with transaction.atomic():
                for product, qty in sale_items:
                    Product.objects.filter(pk=product.pk).update(quantity=product.quantity - qty)
                    Sale.objects.create(
                        product=product,
                        quantity_sold=qty,
                        total_price=product.selling_price * qty,
                        sold_by=request.user,
                    )
        except Exception as e:
            messages.error(request, f'Sale failed: {str(e)}')
            return render(request, template, {'products': products})

        messages.success(request, f'Sale recorded successfully! {len(sale_items)} item(s) sold.')
        return redirect('/sales/')

    return render(request, template, {'products': products})


@login_required(login_url='/login/')
def stock_list(request):
    stocks = StockIn.objects.select_related('product', 'product__category', 'supplier').all().order_by('-date')
    products = Product.objects.select_related('category').all().order_by('quantity')

    template = 'stock/StockList.html' if request.user.is_staff else 'stock/StockListEmployee.html'

    return render(request, template, {
        'stocks': stocks,
        'products': products
    })


@login_required(login_url='/login/')
def add_stock(request):
    products = Product.objects.all()
    suppliers = Supplier.objects.all()
    template = 'stock/AddStock.html' if request.user.is_staff else 'stock/AddStockEmployee.html'

    if request.method == 'POST':
        product_id = request.POST.get('product')
        supplier_id = request.POST.get('supplier')
        quantity_added = request.POST.get('quantity_added')

        product = get_object_or_404(Product, id=product_id)
        supplier = get_object_or_404(Supplier, id=supplier_id)

        StockIn.objects.create(
            product=product,
            supplier=supplier,
            quantity_added=int(quantity_added)
        )

        messages.success(request, 'Stock added successfully')
        return redirect('/stock/')

    return render(request, template, {
        'products': products,
        'suppliers': suppliers
    })


@login_required(login_url='/login/')
def supplier_list(request):
    if not request.user.is_staff:
        return redirect('/employee/dashboard/')

    suppliers = Supplier.objects.all()
    return render(request, 'supplier/SupplierList.html', {'suppliers': suppliers})


@login_required(login_url='/login/')
def add_supplier(request):
    if not request.user.is_staff:
        return redirect('/employee/dashboard/')

    if request.method == 'POST':
        Supplier.objects.create(
            name=request.POST.get('name'),
            contact_number=request.POST.get('contact_number'),
            address=request.POST.get('address')
        )
        messages.success(request, 'Supplier added')
        return redirect('/supplier/')

    return render(request, 'supplier/AddSupplier.html')


@login_required(login_url='/login/')
def edit_supplier(request, supplierId):
    if not request.user.is_staff:
        return redirect('/employee/dashboard/')

    supplier = get_object_or_404(Supplier, id=supplierId)

    if request.method == 'POST':
        supplier.name = request.POST.get('name')
        supplier.contact_number = request.POST.get('contact_number')
        supplier.address = request.POST.get('address')
        supplier.save()
        messages.success(request, 'Supplier updated')
        return redirect('/supplier/')

    return render(request, 'supplier/EditSupplier.html', {'supplier': supplier})


@login_required(login_url='/login/')
def delete_supplier(request, supplierId):
    if not request.user.is_staff:
        return redirect('/employee/dashboard/')

    supplier = get_object_or_404(Supplier, id=supplierId)

    if request.method == 'POST':
        supplier.delete()
        messages.success(request, 'Supplier deleted')
        return redirect('/supplier/')

    return render(request, 'supplier/DeleteSupplier.html', {'supplier': supplier})


@login_required(login_url='/login/')
def analytics(request):
    sales = Sale.objects.select_related(
        'product', 'product__category', 'sold_by'
    ).all().order_by('-date_sold')

    products = Product.objects.select_related('category').all()

    low_stock_count = products.filter(quantity__lte=5).count()

    template = 'other/Analytics.html' if request.user.is_staff else 'other/AnalyticsEmployee.html'

    return render(request, template, {
        'sales': sales,
        'products': products,
        'low_stock_count': low_stock_count,
    })