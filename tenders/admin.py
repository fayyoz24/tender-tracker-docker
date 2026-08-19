from django.contrib import admin

from .models import Tender, TenderStatusHistory


class TenderStatusHistoryInline(admin.TabularInline):
    model = TenderStatusHistory
    extra = 0
    readonly_fields = ["old_status", "new_status", "changed_by", "reason", "changed_at"]
    can_delete = False


@admin.register(Tender)
class TenderAdmin(admin.ModelAdmin):
    list_display = ["title", "status", "contract_amount", "created_at"]
    list_filter = ["status"]
    search_fields = ["title"]
    inlines = [TenderStatusHistoryInline]


@admin.register(TenderStatusHistory)
class TenderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ["tender", "old_status", "new_status", "changed_by", "changed_at"]
    list_filter = ["new_status"]
