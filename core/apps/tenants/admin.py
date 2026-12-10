from django.contrib import admin
from .models import Tenant, TenantFeature


class TenantFeatureInline(admin.TabularInline):
    model = TenantFeature
    extra = 1
    fields = ["feature_name", "is_active", "activated_at", "deactivated_at"]
    readonly_fields = ["activated_at", "deactivated_at"]


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "email", "tier", "is_active", "created_at"]
    list_filter = ["is_active", "tier", "created_at"]
    search_fields = ["name", "email", "slug"]
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ["created_at", "updated_at"]
    inlines = [TenantFeatureInline]


@admin.register(TenantFeature)
class TenantFeatureAdmin(admin.ModelAdmin):
    list_display = [
        "tenant",
        "feature_name",
        "is_active",
        "activated_at",
        "deactivated_at",
    ]
    list_filter = ["is_active", "feature_name", "tenant"]
    search_fields = ["tenant__name", "feature_name"]
    readonly_fields = ["activated_at", "deactivated_at", "created_at", "updated_at"]
    list_editable = ["is_active"]
