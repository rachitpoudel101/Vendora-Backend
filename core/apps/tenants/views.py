from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Tenant, TenantFeature
from .serializers import TenantSerializer, TenantFeatureSerializer


class TenantViewSet(viewsets.ModelViewSet):
    queryset = Tenant.objects.all()
    serializer_class = TenantSerializer
    lookup_field = "id"

    def get_permissions(self):
        """Allow superusers to manage all tenants"""
        return [IsAuthenticated()]

    def get_queryset(self):
        """Allow superusers to see all tenants, others see only their own"""
        if self.request.user.is_superuser or self.request.user.is_super:
            return Tenant.objects.all()
        # Regular users see only their tenant
        if hasattr(self.request.user, "tenant") and self.request.user.tenant:
            return Tenant.objects.filter(id=self.request.user.tenant.id)
        return Tenant.objects.none()

    def destroy(self, request, *args, **kwargs):
        """Delete a tenant - only superusers allowed"""
        # Only superusers can delete tenants
        is_super = request.user.is_superuser or getattr(request.user, "is_super", False)
        if not is_super:
            return Response(
                {"error": "Only superadmin can delete tenants"},
                status=status.HTTP_403_FORBIDDEN,
            )

        instance = self.get_object()
        instance.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    def create(self, request, *args, **kwargs):
        """Create a tenant - only superusers allowed"""
        # Only superusers can create tenants
        is_super = request.user.is_superuser or getattr(request.user, "is_super", False)
        if not is_super:
            return Response(
                {"error": "Only superadmin can create tenants"},
                status=status.HTTP_403_FORBIDDEN,
            )

        return super().create(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        """Update a tenant - only superusers or tenant admin can update their own"""
        instance = self.get_object()
        is_super = request.user.is_superuser or getattr(request.user, "is_super", False)

        # Superusers can update any tenant
        if is_super:
            return super().update(request, *args, **kwargs)

        # Tenant admins can only update their own tenant
        if hasattr(request.user, "tenant") and request.user.tenant == instance:
            return super().update(request, *args, **kwargs)

        return Response(
            {"error": "You can only update your own tenant"},
            status=status.HTTP_403_FORBIDDEN,
        )

    @action(detail=False, methods=["get"])
    def current(self, request):
        """Get current tenant from request"""
        if request.tenant:
            serializer = self.get_serializer(request.tenant)
            return Response(serializer.data)
        return Response({"detail": "No tenant found"}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=["get"])
    def features(self, request, id=None):
        """Get all features for a tenant"""
        tenant = self.get_object()
        features = tenant.features.all()
        serializer = TenantFeatureSerializer(features, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def activate_feature(self, request, id=None):
        """Activate a feature for a tenant"""
        is_super = request.user.is_superuser or getattr(request.user, "is_super", False)
        if not is_super:
            return Response(
                {"error": "Only superadmin can manage features"},
                status=status.HTTP_403_FORBIDDEN,
            )

        tenant = self.get_object()
        feature_name = request.data.get("feature_name")

        if not feature_name:
            return Response(
                {"error": "feature_name is required"}, status=status.HTTP_400_BAD_REQUEST
            )

        feature = tenant.activate_feature(feature_name)
        serializer = TenantFeatureSerializer(feature)
        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def deactivate_feature(self, request, id=None):
        """Deactivate a feature for a tenant"""
        is_super = request.user.is_superuser or getattr(request.user, "is_super", False)
        if not is_super:
            return Response(
                {"error": "Only superadmin can manage features"},
                status=status.HTTP_403_FORBIDDEN,
            )

        tenant = self.get_object()
        feature_name = request.data.get("feature_name")

        if not feature_name:
            return Response(
                {"error": "feature_name is required"}, status=status.HTTP_400_BAD_REQUEST
            )

        feature = tenant.deactivate_feature(feature_name)
        if feature:
            serializer = TenantFeatureSerializer(feature)
            return Response(serializer.data)
        return Response(
            {"error": "Feature not found"}, status=status.HTTP_404_NOT_FOUND
        )

    @action(detail=True, methods=["post"])
    def bulk_manage_features(self, request, id=None):
        """Activate or deactivate multiple features at once"""
        is_super = request.user.is_superuser or getattr(request.user, "is_super", False)
        if not is_super:
            return Response(
                {"error": "Only superadmin can manage features"},
                status=status.HTTP_403_FORBIDDEN,
            )

        tenant = self.get_object()
        features_to_activate = request.data.get("activate", [])
        features_to_deactivate = request.data.get("deactivate", [])

        results = {"activated": [], "deactivated": []}

        for feature_name in features_to_activate:
            feature = tenant.activate_feature(feature_name)
            results["activated"].append(TenantFeatureSerializer(feature).data)

        for feature_name in features_to_deactivate:
            feature = tenant.deactivate_feature(feature_name)
            if feature:
                results["deactivated"].append(TenantFeatureSerializer(feature).data)

        return Response(results)
