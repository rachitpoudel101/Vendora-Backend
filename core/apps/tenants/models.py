from django.db import models


class TenantFeature(models.Model):
    """Model to manage feature activation for each tenant"""

    tenant = models.ForeignKey(
        "Tenant",
        on_delete=models.CASCADE,
        related_name="features",
        help_text="Tenant this feature belongs to",
    )

    # Feature flags
    FEATURE_CHOICES = [
        ("barcode", "Barcode Management"),
        ("batch_tracking", "Batch Number Tracking"),
        ("serial_tracking", "Serial Number Tracking"),
        ("expiry_tracking", "Expiry Date Tracking"),
        ("supplier_management", "Supplier Management"),
        ("multi_unit", "Multi-Unit Conversion"),
        ("discount_system", "Discount System"),
        ("loyalty_program", "Loyalty Program"),
        ("inventory_alerts", "Low Stock Alerts"),
        ("reporting", "Advanced Reporting"),
    ]

    feature_name = models.CharField(
        max_length=50, choices=FEATURE_CHOICES, help_text="Feature identifier"
    )
    is_active = models.BooleanField(
        default=True, help_text="Whether this feature is active for the tenant"
    )
    activated_at = models.DateTimeField(
        auto_now_add=True, help_text="When the feature was activated"
    )
    deactivated_at = models.DateTimeField(
        null=True, blank=True, help_text="When the feature was deactivated"
    )

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "tenant_features"
        unique_together = ("tenant", "feature_name")
        ordering = ["tenant", "feature_name"]

    def __str__(self):
        status = "Active" if self.is_active else "Inactive"
        return f"{self.tenant.name} - {self.get_feature_name_display()} ({status})"


class Tenant(models.Model):
    """Multi-tenant model to isolate data per client"""

    name = models.CharField(max_length=255, unique=True, help_text="Business name")
    slug = models.SlugField(unique=True, help_text="URL-friendly identifier")
    email = models.EmailField(help_text="Primary contact email")
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)

    # Subscription details
    subscription_start = models.DateField(auto_now_add=True)
    subscription_end = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    # Pricing tier
    TIER_CHOICES = [
        ("basic", "Basic"),
        ("professional", "Professional"),
        ("enterprise", "Enterprise"),
    ]
    tier = models.CharField(max_length=20, choices=TIER_CHOICES, default="basic")

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "tenants"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def has_feature(self, feature_name):
        """Check if a specific feature is active for this tenant"""
        try:
            feature = self.features.get(feature_name=feature_name)
            return feature.is_active
        except TenantFeature.DoesNotExist:
            return False

    def activate_feature(self, feature_name):
        """Activate a feature for this tenant"""
        feature, created = TenantFeature.objects.get_or_create(
            tenant=self, feature_name=feature_name, defaults={"is_active": True}
        )
        if not created and not feature.is_active:
            feature.is_active = True
            feature.deactivated_at = None
            feature.save()
        return feature

    def deactivate_feature(self, feature_name):
        """Deactivate a feature for this tenant"""
        from django.utils import timezone

        try:
            feature = self.features.get(feature_name=feature_name)
            feature.is_active = False
            feature.deactivated_at = timezone.now()
            feature.save()
            return feature
        except TenantFeature.DoesNotExist:
            return None
