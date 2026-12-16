from django.contrib import admin, messages

from .models import Registration, Workshop


class RegistrationInline(admin.TabularInline):
    model = Registration
    extra = 0
    can_delete = False
    show_change_link = True
    fields = ("registration_id", "full_name", "email", "status", "submitted_at")
    readonly_fields = ("registration_id", "full_name", "email", "submitted_at")

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Workshop)
class WorkshopAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "scheduled_date", "registration_open")
    list_editable = ("registration_open",)
    list_filter = ("registration_open",)
    search_fields = ("code", "title")
    inlines = [RegistrationInline]


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ("registration_id", "full_name", "workshop", "status", "submitted_at")
    list_display_links = ("registration_id",)
    list_editable = ("status",)
    list_filter = ("workshop", "status")
    search_fields = ("registration_id", "full_name", "email")
    readonly_fields = ("registration_id", "submitted_at")
    list_select_related = ("workshop",)
    fields = (
        "registration_id", "full_name", "email", "phone",
        "workshop", "message", "status", "submitted_at",
    )
    actions = ["mark_confirmed", "mark_cancelled"]

    @admin.action(description="Mark selected registrations as Confirmed")
    def mark_confirmed(self, request, queryset):
        count = queryset.update(status=Registration.Status.CONFIRMED)
        self.message_user(request, f"{count} registration(s) confirmed.", messages.SUCCESS)

    @admin.action(description="Mark selected registrations as Cancelled")
    def mark_cancelled(self, request, queryset):
        count = queryset.update(status=Registration.Status.CANCELLED)
        self.message_user(request, f"{count} registration(s) cancelled.", messages.SUCCESS)
