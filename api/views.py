from django.shortcuts import render
from django.db import models
from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import User, Catalog, Team, TeamMember, TeamCatalog
from .serializers import (
    UserSerializer,
    CatalogSerializer,
    TeamSerializer,
    TeamMemberSerializer,
    TeamCatalogSerializer,
)
from .permissions import IsOwnerOrShared, CanEditCatalog


class UserViewSet(viewsets.ModelViewSet):
    serializer_class = UserSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["plan"]
    search_fields = ["name", "email"]
    ordering_fields = ["created_at", "name"]

    def get_permissions(self):
        if self.action in ["create"]:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return User.objects.none()
        return User.objects.filter(id=user.id)

    @action(detail=False, methods=["get", "patch"], url_path="me")
    def me(self, request):
        if request.method == "GET":
            return Response(UserSerializer(request.user).data)
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class CatalogViewSet(viewsets.ModelViewSet):
    serializer_class = CatalogSerializer
    permission_classes = [IsOwnerOrShared & CanEditCatalog]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["owner"]
    search_fields = ["title"]
    ordering_fields = ["updated_at", "title"]

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Catalog.objects.none()
        # Donos + compartilhados com equipes do usuário
        team_ids = TeamMember.objects.filter(user=user).values_list('team_id', flat=True)
        shared_catalog_ids = TeamCatalog.objects.filter(team_id__in=team_ids).values_list('catalog_id', flat=True)
        return Catalog.objects.filter(models.Q(owner=user) | models.Q(id__in=shared_catalog_ids)).distinct()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class TeamViewSet(viewsets.ModelViewSet):
    serializer_class = TeamSerializer
    permission_classes = [IsOwnerOrShared]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["owner"]
    search_fields = ["name"]
    ordering_fields = ["created_at", "name"]

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Team.objects.none()
        team_ids = TeamMember.objects.filter(user=user).values_list('team_id', flat=True)
        return Team.objects.filter(models.Q(owner=user) | models.Q(id__in=team_ids)).distinct()

    def perform_create(self, serializer):
        team = serializer.save(owner=self.request.user)
        TeamMember.objects.get_or_create(team=team, user=self.request.user, defaults={"role": "owner"})

    @action(detail=True, methods=["post"], url_path="add-member")
    def add_member(self, request, pk=None):
        team = self.get_object()
        user_id = request.data.get("user")
        role = request.data.get("role", "viewer")
        member, created = TeamMember.objects.get_or_create(team=team, user_id=user_id, defaults={"role": role})
        if not created:
            member.role = role
            member.save()
        return Response(TeamMemberSerializer(member).data)


class TeamMemberViewSet(viewsets.ModelViewSet):
    serializer_class = TeamMemberSerializer
    permission_classes = [IsOwnerOrShared]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["team", "user", "role"]
    search_fields = ["team__name", "user__email"]
    ordering_fields = ["joined_at"]

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return TeamMember.objects.none()
        team_ids = TeamMember.objects.filter(user=user).values_list('team_id', flat=True)
        return TeamMember.objects.filter(models.Q(user=user) | models.Q(team_id__in=team_ids)).distinct()


class TeamCatalogViewSet(viewsets.ModelViewSet):
    serializer_class = TeamCatalogSerializer
    permission_classes = [IsOwnerOrShared]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["team", "catalog", "permissions", "shared_by"]
    search_fields = ["team__name", "catalog__title"]
    ordering_fields = ["id"]

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return TeamCatalog.objects.none()
        team_ids = TeamMember.objects.filter(user=user).values_list('team_id', flat=True)
        return TeamCatalog.objects.filter(models.Q(shared_by=user) | models.Q(team_id__in=team_ids)).distinct()

    def perform_create(self, serializer):
        serializer.save(shared_by=self.request.user)
