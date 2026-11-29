from django.contrib import admin
from .models import Brand, Lead, Vehicle, VehiclePhoto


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
    list_display = ("name", "phone", "vehicle_display", "intent", "status", "created_at")
    list_filter = ("status", "intent", "created_at")
    search_fields = ("name", "phone", "vehicle_snapshot", "vehicle__model", "vehicle__brand__name")
    list_editable = ("status",)
    readonly_fields = ("vehicle", "vehicle_snapshot", "created_at")

    @admin.display(description="Veículo")
    def vehicle_display(self, obj):
        return obj.vehicle_snapshot or (str(obj.vehicle) if obj.vehicle else "Veículo removido")