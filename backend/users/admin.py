from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from simple_history.admin import SimpleHistoryAdmin
from .models import User, Customer, Driver, Owner, Admin


@admin.register(User)
class UserAdmin(BaseUserAdmin, SimpleHistoryAdmin):
    list_display = ['email', 'phone', 'role', 'is_verified', 'is_active', 'created_at']
    list_filter = ['role', 'is_verified', 'is_active', 'created_at']
    search_fields = ['email', 'phone']
    ordering = ['-created_at']
    history_list_display = ['email', 'role', 'is_active']
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('phone', 'role')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'is_verified')}),
        ('Important dates', {'fields': ('last_login', 'created_at')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'phone', 'role', 'password1', 'password2'),
        }),
    )
    
    readonly_fields = ['created_at', 'last_login']


@admin.register(Customer)
class CustomerAdmin(SimpleHistoryAdmin):
    list_display = ['user', 'national_id', 'rating', 'total_rides', 'created_at']
    search_fields = ['user__email', 'national_id']
    list_filter = ['created_at']
    history_list_display = ['national_id', 'rating', 'total_rides']


@admin.register(Driver)
class DriverAdmin(SimpleHistoryAdmin):
    list_display = ['user', 'national_id', 'driver_license', 'plate_number', 'rating', 'is_available', 'total_rides']
    search_fields = ['user__email', 'national_id', 'driver_license', 'plate_number']
    list_filter = ['is_available', 'created_at']
    history_list_display = ['national_id', 'is_available', 'rating', 'total_rides']


@admin.register(Owner)
class OwnerAdmin(SimpleHistoryAdmin):
    list_display = ['user', 'national_id', 'company_name', 'created_at']
    search_fields = ['user__email', 'national_id', 'company_name']
    list_filter = ['created_at']
    history_list_display = ['national_id', 'company_name']


@admin.register(Admin)
class AdminProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'created_at']
    search_fields = ['user__email']