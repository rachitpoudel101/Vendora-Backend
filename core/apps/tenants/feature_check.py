"""
Feature check utilities and mixins for tenant-wise feature management
"""

from rest_framework.response import Response
from rest_framework import status
from functools import wraps


def require_feature(feature_name):
    """
    Decorator to check if a tenant has a specific feature enabled
    Usage:
        @require_feature('barcode')
        def my_view(request):
            # Your view logic
    """

    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Check if tenant exists
            if not hasattr(request, "tenant") or not request.tenant:
                return Response(
                    {"error": "Tenant not found"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Check if feature is enabled
            if not request.tenant.has_feature(feature_name):
                return Response(
                    {
                        "error": f"Feature '{feature_name}' is not enabled for your tenant",
                        "feature_required": feature_name,
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


class FeatureRequiredMixin:
    """
    Mixin for ViewSets to check feature availability
    Usage:
        class MyViewSet(FeatureRequiredMixin, viewsets.ModelViewSet):
            required_feature = 'barcode'
            # or
            feature_map = {
                'list': None,  # No feature required
                'create': 'barcode',  # Requires barcode feature
                'update': 'barcode',
            }
    """

    required_feature = None
    feature_map = None

    def check_feature_access(self, request):
        """Check if tenant has required feature"""
        # Determine which feature to check
        feature_to_check = None

        if self.feature_map:
            # Use action-specific feature from feature_map
            action = getattr(self, "action", None)
            feature_to_check = self.feature_map.get(action)
        elif self.required_feature:
            # Use class-level required_feature
            feature_to_check = self.required_feature

        # If no feature required, allow access
        if not feature_to_check:
            return None

        # Check tenant exists
        if not hasattr(request, "tenant") or not request.tenant:
            return Response(
                {"error": "Tenant not found"}, status=status.HTTP_400_BAD_REQUEST
            )

        # Check if feature is enabled
        if not request.tenant.has_feature(feature_to_check):
            return Response(
                {
                    "error": f"Feature '{feature_to_check}' is not enabled for your tenant",
                    "feature_required": feature_to_check,
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        return None

    def dispatch(self, request, *args, **kwargs):
        """Override dispatch to check feature access"""
        feature_check = self.check_feature_access(request)
        if feature_check:
            return feature_check
        return super().dispatch(request, *args, **kwargs)


class ConditionalFieldMixin:
    """
    Mixin to conditionally include fields based on tenant features
    Usage:
        class MySerializer(ConditionalFieldMixin, serializers.ModelSerializer):
            feature_fields = {
                'barcode': ['barcode', 'barcode_type'],
                'batch_tracking': ['batch_number'],
            }
    """

    feature_fields = {}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Get tenant from context
        request = self.context.get("request")
        if not request or not hasattr(request, "tenant") or not request.tenant:
            return

        tenant = request.tenant

        # Remove fields that are not enabled for this tenant
        fields_to_remove = []
        for feature_name, field_names in self.feature_fields.items():
            if not tenant.has_feature(feature_name):
                fields_to_remove.extend(field_names)

        # Remove fields
        for field_name in fields_to_remove:
            if field_name in self.fields:
                self.fields.pop(field_name)
