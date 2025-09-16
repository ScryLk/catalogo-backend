from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from .authentication import EmailTokenObtainPairView
from .views import UserViewSet, CatalogViewSet, TeamViewSet, TeamMemberViewSet, TeamCatalogViewSet

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'catalogs', CatalogViewSet, basename='catalog')
router.register(r'teams', TeamViewSet, basename='team')
router.register(r'team-members', TeamMemberViewSet, basename='team-member')
router.register(r'team-catalogs', TeamCatalogViewSet, basename='team-catalog')

urlpatterns = [
    path('auth/token/', EmailTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('', include(router.urls)),
]
