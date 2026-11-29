import io
import tempfile
from urllib.parse import unquote

from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.db import connection
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from PIL import Image

from vehicles.models import Brand, Lead, Vehicle, VehiclePhoto

WHATSAPP = "5581900000000"


def make_image(name):
    buffer = io.BytesIO()
    Image.new("RGB", (10, 10), "red").save(buffer, "PNG")
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")


def make_vehicle(brand, **extra):
    data = dict(
        brand=brand,
        model="Corolla",
        year_manufacture=2020,
        year_model=2020,
        color="Prata",
        price="100020.00",
        mileage=52000,
    )
    data.update(extra)
    return Vehicle.objects.create(**data)


@override_settings(MEDIA_ROOT=tempfile.mkdtemp(), WHATSAPP_NUMBER=WHATSAPP)
class VehicleViewsTests(TestCase):
    def setUp(self):
        self.brand = Brand.objects.create(name="Toyota")

    def test_home_e_estoque_nao_fazem_consulta_por_carro(self):
        for i in range(10):
            vehicle = make_vehicle(self.brand, model=f"Modelo{i}", is_featured=i < 6)
            VehiclePhoto.objects.create(vehicle=vehicle, image=make_image(f"a{i}.png"), is_cover=True)
            VehiclePhoto.objects.create(vehicle=vehicle, image=make_image(f"b{i}.png"))

        for url in ("/", "/veiculos/"):
            with CaptureQueriesContext(connection) as queries:
                response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
            self.assertLessEqual(len(queries), 5, f"Muitas consultas em {url}")

    def test_veiculo_vendido_nao_mostra_formulario_nem_cria_lead(self):
        vehicle = make_vehicle(self.brand, status=Vehicle.StatusChoices.SOLD)
        url = f"/veiculos/{vehicle.slug}/"
        response = self.client.get(url)
        self.assertContains(response, "Este veículo está vendido")
        self.assertNotContains(response, "Continuar no WhatsApp")
        self.client.post(url, {"name": "Ana", "phone": "81999999999", "intent": "interesse"})
        self.assertEqual(Lead.objects.count(), 0)

    def test_veiculo_disponivel_cria_lead_e_abre_whatsapp(self):
        vehicle = make_vehicle(self.brand)
        url = f"/veiculos/{vehicle.slug}/"
        response = self.client.post(url, {"name": "Ana", "phone": "81999999999", "intent": "interesse"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Lead.objects.count(), 1)
        location = unquote(response["Location"])
        self.assertTrue(location.startswith(f"https://wa.me/{WHATSAPP}?text="))
        self.assertIn("R$ 100.020,00", location)
        self.assertIn(url, location)

    def test_lead_corta_campos_longos_e_corrige_intencao_invalida(self):
        vehicle = make_vehicle(self.brand)
        long_valid_phone = "+55 (81) 9 9999-9999" + (" " * 30)
        self.client.post(
            f"/veiculos/{vehicle.slug}/",
            {"name": "A" * 500, "phone": long_valid_phone, "intent": "qualquer-coisa"},
        )
        lead = Lead.objects.get()
        self.assertEqual(len(lead.name), 100)
        self.assertLessEqual(len(lead.phone), 25)
        self.assertEqual(lead.intent, Lead.IntentChoices.INTEREST)

    def test_telefone_invalido_e_anti_spam(self):
        vehicle = make_vehicle(self.brand)
        url = f"/veiculos/{vehicle.slug}/"

        # Telefone curto demais não cria lead
        resp_bad = self.client.post(url, {"name": "Ana", "phone": "123", "intent": "interesse"})
        self.assertEqual(resp_bad.status_code, 200)
        self.assertEqual(Lead.objects.count(), 0)

        # Primeiro envio válido passa
        resp_ok = self.client.post(url, {"name": "Ana", "phone": "81999999999", "intent": "interesse"})
        self.assertEqual(resp_ok.status_code, 302)
        self.assertEqual(Lead.objects.count(), 1)

        # Segundo envio imediato é bloqueado pelo cooldown
        resp_spam = self.client.post(url, {"name": "Ana", "phone": "81999999999", "intent": "interesse"})
        self.assertEqual(resp_spam.status_code, 200)
        self.assertEqual(Lead.objects.count(), 1)

    def test_lead_sobrevive_a_exclusao_do_veiculo(self):
        vehicle = make_vehicle(self.brand)
        lead = Lead.objects.create(vehicle=vehicle, name="Carlos", phone="81988887777")
        vehicle.delete()
        lead.refresh_from_db()
        self.assertIsNone(lead.vehicle)
        self.assertEqual(lead.vehicle_snapshot, "Toyota Corolla 2020/2020")

    def test_setup_lojista_cria_grupo(self):
        call_command("setup_lojista")
        group = Group.objects.get(name="Lojista")
        self.assertGreater(group.permissions.count(), 0)

    def test_busca_nao_injeta_html(self):
        response = self.client.get("/veiculos/", {"q": "<script>alert(1)</script>"})
        self.assertNotContains(response, "<script>alert(1)</script>")

    def test_rodape_nao_divulga_painel_administrativo(self):
        response = self.client.get("/")
        self.assertNotContains(response, "/gestao/")