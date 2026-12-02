import re
from urllib.parse import quote
from django.conf import settings
from django.contrib import admin
from django.utils.html import format_html
from .models import Brand, Lead, Vehicle, VehiclePhoto

admin.site.site_header = f"{settings.SITE_NAME} • Gestão de Estoque"
admin.site.site_title = f"{settings.SITE_NAME} | Gestão"
admin.site.index_title = "Painel Administrativo"


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name",)
    readonly_fields = ("slug",)


class VehiclePhotoInline(admin.TabularInline):
    model = VehiclePhoto
    extra = 3
    fields = ("image", "is_cover", "order")


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = (
        "brand",
        "model",
        "year_model",
        "price",
        "mileage",
        "status",
        "is_featured",
    )
    list_filter = ("status", "is_featured", "brand", "fuel", "transmission")
    search_fields = ("brand__name", "model", "version", "description")
    list_editable = ("price", "status", "is_featured")
    readonly_fields = ("slug", "created_at", "updated_at")
    inlines = [VehiclePhotoInline]

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        vehicle = form.instance
        photos = list(vehicle.photos.all())
        if photos and not any(p.is_cover for p in photos):
            first = photos[0]
            first.is_cover = True
            first.save(update_fields=["is_cover"])


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "whatsapp_action", "vehicle_display", "intent", "status", "created_at")
    list_filter = ("status", "intent", "created_at")
    search_fields = ("name", "phone", "vehicle_snapshot", "vehicle__model", "vehicle__brand__name")
    list_editable = ("status",)
    readonly_fields = ("vehicle", "vehicle_snapshot", "created_at")

    @admin.display(description="Veículo")
    def vehicle_display(self, obj):
        return obj.vehicle_snapshot or (str(obj.vehicle) if obj.vehicle else "Veículo removido")

    @admin.display(description="Atendimento")
    def whatsapp_action(self, obj):
        digits = re.sub(r"\D", "", obj.phone or "")
        if not digits:
            return "-"
        if not digits.startswith("55") and len(digits) in (10, 11):
            digits = f"55{digits}"
        veiculo = obj.vehicle_snapshot or (str(obj.vehicle) if obj.vehicle else "um veículo")
        msg = f"Olá, {obj.name}! Aqui é da {settings.SITE_NAME}. Vi seu interesse no {veiculo} em nosso site. Como posso ajudar?"
        url = f"https://wa.me/{digits}?text={quote(msg)}"
        return format_html(
            '<a href="{}" target="_blank" rel="noopener noreferrer" '
            'style="display:inline-block;padding:4px 10px;background:#059669;color:#fff;'
            'border-radius:6px;font-weight:600;font-size:12px;text-decoration:none;">'
            'Chamar no WhatsApp</a>',
            url,
        )