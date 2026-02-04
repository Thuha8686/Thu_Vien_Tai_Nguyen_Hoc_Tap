from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Sum
from django.db import models
from .models import Category, Resource, Comment, User
from .forms import RegisterForm, LoginForm, UserProfileForm


def home(request):
    """Trang chủ"""
    # Lấy các danh mục kèm số lượng tài nguyên
    categories = Category.objects.annotate(
        resource_count=Count('resources')
    )[:8]
    
    # Lấy tài nguyên mới nhất
    latest_resources = Resource.objects.filter(
        status='approved'
    ).select_related('category', 'author')[:6]
    
    # Lấy tài nguyên phổ biến nhất (theo lượt tải)
    popular_resources = Resource.objects.filter(
        status='approved'
    ).select_related('category', 'author').order_by('-downloads_count')[:6]
    
    # Thống kê tổng quan
    stats = {
        'total_resources': Resource.objects.filter(status='approved').count(),
        'total_categories': Category.objects.count(),
        'total_users': User.objects.filter(is_active=True).count(),
        'total_downloads': Resource.objects.aggregate(
            total=Sum('downloads_count')
        )['total'] or 0
    }
    
    context = {
        'categories': categories,
        'latest_resources': latest_resources,
        'popular_resources': popular_resources,
        'stats': stats,
    }
    
    return render(request, 'home.html', context)


def register_view(request):
    """Đăng ký tài khoản"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Chào mừng {user.username}! Tài khoản của bạn đã được tạo thành công.')
            return redirect('home')
        else:
            messages.error(request, 'Vui lòng kiểm tra lại thông tin đăng ký.')
    else:
        form = RegisterForm()
    
    return render(request, 'auth/register.html', {'form': form})


def login_view(request):
    """Đăng nhập"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Chào mừng trở lại, {user.username}!')
                next_url = request.GET.get('next', 'home')
                return redirect(next_url)
        else:
            messages.error(request, 'Tên đăng nhập hoặc mật khẩu không chính xác.')
    else:
        form = LoginForm()
    
    return render(request, 'auth/login.html', {'form': form})


@login_required
def logout_view(request):
    """Đăng xuất"""
    logout(request)
    messages.success(request, 'Bạn đã đăng xuất thành công.')
    return redirect('home')


@login_required
def profile_view(request):
    """Trang hồ sơ người dùng"""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Hồ sơ của bạn đã được cập nhật!')
            return redirect('profile')
    else:
        form = UserProfileForm(instance=request.user)
    
    # Thống kê của user
    user_stats = {
        'total_resources': Resource.objects.filter(author=request.user).count(),
        'total_bookmarks': request.user.bookmarks.count(),
        'total_comments': request.user.comments.count(),
        'total_downloads': Resource.objects.filter(author=request.user).aggregate(
            total=Sum('downloads_count')
        )['total'] or 0,
    }
    
    context = {
        'form': form,
        'user_stats': user_stats,
    }
    
    return render(request, 'auth/profile.html', context)
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Sum, Q, Avg
from django.db import models
from django.core.paginator import Paginator
from .models import Category, Resource, Comment, User, Bookmark, DownloadHistory
from .forms import RegisterForm, LoginForm, UserProfileForm


# ... (các views cũ giữ nguyên) ...


def resource_list(request):
    """Danh sách tài nguyên"""
    resources = Resource.objects.filter(status='approved').select_related('category', 'author')
    
    # Tìm kiếm
    search_query = request.GET.get('search', '')
    if search_query:
        resources = resources.filter(
            Q(title__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
    
    # Lọc theo danh mục
    category_id = request.GET.get('category', '')
    if category_id:
        resources = resources.filter(category_id=category_id)
    
    # Lọc theo loại tài nguyên
    resource_type = request.GET.get('type', '')
    if resource_type:
        resources = resources.filter(resource_type=resource_type)
    
    # Sắp xếp
    sort_by = request.GET.get('sort', '-created_at')
    if sort_by in ['-created_at', 'title', '-downloads_count', '-views_count']:
        resources = resources.order_by(sort_by)
    
    # Phân trang
    paginator = Paginator(resources, 12)  # 12 tài nguyên mỗi trang
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Lấy tất cả danh mục để hiển thị filter
    categories = Category.objects.all()
    
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'search_query': search_query,
        'selected_category': category_id,
        'selected_type': resource_type,
        'selected_sort': sort_by,
    }
    
    return render(request, 'resources/resource_list.html', context)


def resource_detail(request, pk):
    """Chi tiết tài nguyên"""
    resource = get_object_or_404(
        Resource.objects.select_related('category', 'author'),
        pk=pk
    )
    
    # Tăng lượt xem
    resource.views_count += 1
    resource.save(update_fields=['views_count'])
    
    # Lấy bình luận
    comments = resource.comments.select_related('user').order_by('-created_at')
    
    # Tính rating trung bình
    avg_rating = comments.aggregate(Avg('rating'))['rating__avg'] or 0
    
    # Kiểm tra user đã bookmark chưa
    is_bookmarked = False
    if request.user.is_authenticated:
        is_bookmarked = Bookmark.objects.filter(
            user=request.user, 
            resource=resource
        ).exists()
    
    # Tài nguyên liên quan (cùng danh mục)
    related_resources = Resource.objects.filter(
        category=resource.category,
        status='approved'
    ).exclude(pk=pk)[:4]
    
    context = {
        'resource': resource,
        'comments': comments,
        'avg_rating': avg_rating,
        'is_bookmarked': is_bookmarked,
        'related_resources': related_resources,
    }
    
    return render(request, 'resources/resource_detail.html', context)


def category_list(request):
    """Danh sách danh mục"""
    categories = Category.objects.annotate(
        resource_count=Count('resources', filter=Q(resources__status='approved'))
    ).order_by('name')
    
    context = {
        'categories': categories,
    }
    
    return render(request, 'resources/category_list.html', context)


@login_required
def toggle_bookmark(request, pk):
    """Thêm/Xóa bookmark"""
    resource = get_object_or_404(Resource, pk=pk)
    
    bookmark, created = Bookmark.objects.get_or_create(
        user=request.user,
        resource=resource
    )
    
    if not created:
        bookmark.delete()
        messages.success(request, 'Đã xóa khỏi danh sách yêu thích.')
    else:
        messages.success(request, 'Đã thêm vào danh sách yêu thích.')
    
    return redirect('resource_detail', pk=pk)


@login_required
def download_resource(request, pk):
    """Tải xuống tài nguyên"""
    resource = get_object_or_404(Resource, pk=pk, status='approved')
    
    # Ghi lại lịch sử tải xuống
    DownloadHistory.objects.create(
        user=request.user,
        resource=resource,
        ip_address=request.META.get('REMOTE_ADDR')
    )
    
    # Tăng số lượt tải
    resource.downloads_count += 1
    resource.save(update_fields=['downloads_count'])
    
    messages.success(request, f'Đang tải xuống: {resource.title}')
    
    # Redirect đến file hoặc link
    if resource.file:
        return redirect(resource.file.url)
    elif resource.external_link:
        return redirect(resource.external_link)
    else:
        messages.error(request, 'Tài nguyên không có file để tải.')
        return redirect('resource_detail', pk=pk)


@login_required
def my_bookmarks(request):
    """Danh sách tài nguyên đã bookmark"""
    bookmarks = Bookmark.objects.filter(
        user=request.user
    ).select_related('resource__category', 'resource__author')
    
    context = {
        'bookmarks': bookmarks,
    }
    
    return render(request, 'resources/my_bookmarks.html', context)