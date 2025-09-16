from django.contrib import admin
from .models import User, Catalog, Team, TeamMember, TeamCatalog


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("email", "name", "plan", "is_active", "is_staff", "created_at")
    search_fields = ("email", "name")
    list_filter = ("plan", "is_active", "is_staff")


@admin.register(Catalog)
class CatalogAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "updated_at")
    search_fields = ("title", "owner__email")
    list_filter = ("updated_at",)


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "created_at")
    search_fields = ("name", "owner__email")


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ("team", "user", "role", "joined_at")
    list_filter = ("role",)
    search_fields = ("team__name", "user__email")


@admin.register(TeamCatalog)
class TeamCatalogAdmin(admin.ModelAdmin):
    list_display = ("team", "catalog", "permissions", "shared_by")
    list_filter = ("permissions",)
    search_fields = ("team__name", "catalog__title", "shared_by__email")
