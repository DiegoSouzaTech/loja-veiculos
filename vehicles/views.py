import re
import time
from urllib.parse import quote
from django.conf import settings
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.formats import number_format
from .models import Brand, Lead, Vehicle

LEAD_COOLDOWN_SECONDS = 120


def vehicle_list(request):
    vehicles = (
        Vehicle.objects.filter(status=Vehicle.StatusChoices.AVAILABLE)
        .select_related("brand")
        .prefetch_related("photos")
    )
    brands = Brand.objects.all()

    brand_slug = request.GET.get("marca")
    query = (request.GET.get("q") or "").strip()

    if brand_slug:
        vehicles = vehicles.filter(brand__slug=brand_slug)

    if query:
        for term in query.split()[:6]:
            vehicles = vehicles.filter(
                Q(brand__name__icontains=term)
                | Q(model__icontains=term)
                | Q(version__icontains=term)
            )

    context = {
        "vehicles": vehicles,
        "brands": brands,
        "selected_brand": brand_slug,
        "query": query,
    }
    return render(request, "vehicles/vehicle_list.html", context)


def vehicle_detail(request, slug):
    vehicle = get_object_or_404(
        Vehicle.objects.select_related("brand").prefetch_related("photos"),
        slug=slug,
    )
    is_available = vehicle.status == Vehicle.StatusChoices.AVAILABLE
    form_error = ""
    form_values = {"name": "", "phone": "", "intent": Lead.IntentChoices.INTEREST}

    photos = list(vehicle.photos.all())
    cover_photo = next((p for p in photos if p.is_cover), photos[0] if photos else None)
    og_image_url = request.build_absolute_uri(cover_photo.image.url) if cover_photo else ""

    if request.method == "POST" and is_available:
        name = request.POST.get("name", "").strip()[:100]
        phone = request.POST.get("phone", "").strip()[:25]
        intent = request.POST.get("intent", "")
        if intent not in Lead.IntentChoices.values:
            intent = Lead.IntentChoices.INTEREST

        form_values = {"name": name, "phone": phone, "intent": intent}
        digits = re.sub(r"\D", "", phone)

        session_key = f"lead_sent_{vehicle.pk}"
        last_sent = request.session.get(session_key, 0)
        now = time.time()

        if not name or len(name) < 2:
            form_error = "Por favor, informe seu nome completo."
        elif len(digits) < 10 or len(digits) > 13:
            form_error = "Informe um WhatsApp válido com DDD (ex.: 81 99999-9999)."
        elif now - last_sent < LEAD_COOLDOWN_SECONDS:
            form_error = "Você já enviou uma solicitação para este veículo há instantes. Aguarde 2 minutos ou chame no botão flutuante do WhatsApp."
        else:
            lead = Lead.objects.create(
                vehicle=vehicle,
                vehicle_snapshot=str(vehicle),
                name=name,
                phone=phone,
                intent=intent,
            )
            request.session[session_key] = now

            if settings.WHATSAPP_NUMBER:
                intent_label = lead.get_intent_display()
                preco = number_format(vehicle.price, decimal_pos=2, force_grouping=True)
                vehicle_url = request.build_absolute_uri(request.path)
                message = (
                    f"Olá! Me chamo *{lead.name}*. "
                    f"Vi o *{vehicle}* (R$ {preco}) no site da *{settings.SITE_NAME}*: "
                    f"{vehicle_url} "
                    f"e gostaria de falar sobre: _{intent_label}_."
                )
                whatsapp_url = f"https://wa.me/{settings.WHATSAPP_NUMBER}?text={quote(message)}"
                return redirect(whatsapp_url)
            return redirect("vehicles:detail", slug=vehicle.slug)

    context = {
        "vehicle": vehicle,
        "is_available": is_available,
        "intent_choices": Lead.IntentChoices.choices,
        "whatsapp_number": settings.WHATSAPP_NUMBER,
        "form_error": form_error,
        "form_values": form_values,
        "og_image_url": og_image_url,
    }
    return render(request, "vehicles/vehicle_detail.html", context)