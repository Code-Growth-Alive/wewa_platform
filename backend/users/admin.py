from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from simple_history.admin import SimpleHistoryAdmin
from .models import User, Customer, Driver, Owner, Admin
from .forms import AdminAuthenticationForm

# Customize admin site
admin.site.login_form = AdminAuthenticationForm
admin.site.login_template = 'admin/login.html'


@admin.register(User)
class UserAdmin(BaseUserAdmin, SimpleHistoryAdmin):
    list_display = ['username', 'phone', 'email', 'role', 'is_verified', 'is_active', 'created_at']
    list_filter = ['role', 'is_verified', 'is_active', 'created_at']
    search_fields = ['username', 'email', 'phone']
    ordering = ['-created_at']
    
    fieldsets = (
        (None, {'fields': ('phone', 'password')}),
        ('Personal Info', {'fields': ('username', 'email', 'role')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'is_verified')}),
        ('Important dates', {'fields': ('last_login', 'created_at')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'phone', 'email', 'role', 'password1', 'password2'),
        }),
    )
    
    readonly_fields = ['created_at', 'last_login']


@admin.register(Customer)
class CustomerAdmin(SimpleHistoryAdmin):
    list_display = ['user', 'national_id', 'rating', 'total_rides', 'created_at']
    search_fields = ['user__username', 'user__phone', 'user__email', 'national_id']


@admin.register(Driver)
class DriverAdmin(SimpleHistoryAdmin):
    list_display = ['user', 'national_id', 'driver_license', 'rating', 'is_available', 'total_rides']
    search_fields = ['user__username', 'user__phone', 'user__email', 'national_id', 'driver_license']


@admin.register(Owner)
class OwnerAdmin(SimpleHistoryAdmin):
    list_display = ['user', 'national_id', 'company_name', 'created_at']
    search_fields = ['user__username', 'user__phone', 'user__email', 'national_id']


@admin.register(Admin)
class AdminProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'created_at']
    search_fields = ['user__username', 'user__phone', 'user__email']
