from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand
from vehicles.models import Brand, Lead, Vehicle, VehiclePhoto


class Command(BaseCommand):
    help = "Cria ou atualiza o grupo de permissões 'Lojista' no painel administrativo."

    def handle(self, *args, **options):
        group, created = Group.objects.get_or_create(name="Lojista")
        allowed_models = [Brand, Vehicle, VehiclePhoto, Lead]
        content_types = ContentType.objects.get_for_models(*allowed_models).values()
        permissions = Permission.objects.filter(content_type__in=content_types)
        group.permissions.set(permissions)

        status = "criado" if created else "atualizado"
        self.stdout.write(self.style.SUCCESS(f"Grupo 'Lojista' {status} com {permissions.count()} permissões."))