from django.contrib import admin
from .models import Ticket, TicketReply


class TicketReplyInline(admin.TabularInline):
    model = TicketReply
    extra = 0
    readonly_fields = ('reply_id', 'author', 'message', 'created_at')


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('ticket_id', 'subject', 'customer', 'status', 'priority', 'assigned_to', 'created_at')
    list_filter = ('status', 'priority', 'created_at')
    search_fields = ('ticket_id', 'subject', 'message', 'customer__customer_id', 'customer__user__email')
    raw_id_fields = ('customer', 'assigned_to')
    inlines = (TicketReplyInline,)
    list_select_related = ('customer', 'assigned_to')
    actions = ('mark_as_open', 'mark_as_pending', 'mark_as_closed')

    def mark_as_open(self, request, queryset):
        queryset.update(status=Ticket.STATUS_OPEN)
    mark_as_open.short_description = 'Mark selected tickets as Open'

    def mark_as_pending(self, request, queryset):
        queryset.update(status=Ticket.STATUS_PENDING)
    mark_as_pending.short_description = 'Mark selected tickets as Pending'

    def mark_as_closed(self, request, queryset):
        queryset.update(status=Ticket.STATUS_CLOSED)
    mark_as_closed.short_description = 'Mark selected tickets as Closed'
