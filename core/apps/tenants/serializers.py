from rest_framework import serializers
from .models import Tenant, TenantFeature


class TenantFeatureSerializer(serializers.ModelSerializer):
    """Serializer for tenant feature management"""

    feature_display = serializers.CharField(
        source="get_feature_name_display", read_only=True
    )

    class Meta:
        model = TenantFeature
        fields = [
            "id",
            "tenant",
            "feature_name",
            "feature_display",
            "is_active",
            "activated_at",
            "deactivated_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "activated_at",
            "deactivated_at",
            "created_at",
            "updated_at",
        ]


class TenantSerializer(serializers.ModelSerializer):
    features = TenantFeatureSerializer(many=True, read_only=True)
    active_features = serializers.SerializerMethodField()

    class Meta:
        model = Tenant
        fields = [
            "id",
            "name",
            "slug",
            "email",
            "phone",
            "address",
            "subscription_start",
            "subscription_end",
            "is_active",
            "tier",
            "features",
            "active_features",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_active_features(self, obj):
        """Return list of active feature names"""
        return [
            feature.feature_name
            for feature in obj.features.filter(is_active=True)
        ]
