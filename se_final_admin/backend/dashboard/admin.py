# dashboard/admin.py
from django.contrib import admin
from django.contrib.admin.sites import NotRegistered
from .models import Contributor, WalletDeposit, ContentFlag

# Defensive: if kisi ne kahin aur register kiya ho, to pehle unregister kardo
for model in (Contributor, WalletDeposit, ContentFlag):
    try:
        admin.site.unregister(model)
    except NotRegistered:
        pass


@admin.register(Contributor)
class ContributorAdmin(admin.ModelAdmin):
    list_display = ("id", "display_name", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("display_name", "user__email", "user__username")
    readonly_fields = ("created_at", "updated_at", "approved_at", "rejected_at")
    list_select_related = ("user", "approved_by")


@admin.register(WalletDeposit)
class WalletDepositAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "amount", "created_at")
    search_fields = ("user__email", "user__username")
    readonly_fields = ("created_at",)


@admin.register(ContentFlag)
class ContentFlagAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "reason", "created_at")
    search_fields = ("user__email", "user__username", "reason")
    readonly_fields = ("created_at",)
