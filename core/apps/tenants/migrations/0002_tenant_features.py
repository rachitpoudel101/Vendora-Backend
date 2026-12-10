# Generated migration for TenantFeature model

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("tenants", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="TenantFeature",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "feature_name",
                    models.CharField(
                        choices=[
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
                        ],
                        help_text="Feature identifier",
                        max_length=50,
                    ),
                ),
                (
                    "is_active",
                    models.BooleanField(
                        default=True,
                        help_text="Whether this feature is active for the tenant",
                    ),
                ),
                (
                    "activated_at",
                    models.DateTimeField(
                        auto_now_add=True, help_text="When the feature was activated"
                    ),
                ),
                (
                    "deactivated_at",
                    models.DateTimeField(
                        blank=True,
                        help_text="When the feature was deactivated",
                        null=True,
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "tenant",
                    models.ForeignKey(
                        help_text="Tenant this feature belongs to",
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="features",
                        to="tenants.tenant",
                    ),
                ),
            ],
            options={
                "db_table": "tenant_features",
                "ordering": ["tenant", "feature_name"],
            },
        ),
        migrations.AlterUniqueTogether(
            name="tenantfeature",
            unique_together={("tenant", "feature_name")},
        ),
    ]
