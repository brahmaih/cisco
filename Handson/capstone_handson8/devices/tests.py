from django.contrib import admin
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from io import StringIO

from devices.admin import DeviceAdmin
from devices.models import Device


class DeviceModelTests(TestCase):
    def test_status_defaults_to_online(self):
        device = Device.objects.create(
            device_id="NP-TEST-01",
            device_name="Test router",
            device_type=Device.DeviceType.ROUTER,
            ip_address="10.0.0.1",
            location="Chennai",
        )
        self.assertEqual(device.status, Device.Status.ONLINE)

    def test_device_id_is_unique(self):
        values = {
            "device_name": "Test router",
            "device_type": Device.DeviceType.ROUTER,
            "ip_address": "10.0.0.1",
            "location": "Chennai",
        }
        Device.objects.create(device_id="NP-TEST-02", **values)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Device.objects.create(device_id="NP-TEST-02", **values)

    def test_string_representation(self):
        device = Device.objects.create(
            device_id="NP-TEST-03",
            device_name="Edge router",
            device_type=Device.DeviceType.ROUTER,
            ip_address="10.0.0.3",
            location="Mumbai",
        )
        self.assertEqual(str(device), "NP-TEST-03 - Edge router")

    def test_device_is_registered_with_expected_admin_options(self):
        model_admin = admin.site._registry[Device]
        self.assertIsInstance(model_admin, DeviceAdmin)
        self.assertEqual(model_admin.list_display, ("device_id", "device_name", "device_type", "ip_address", "status", "location"))
        self.assertEqual(model_admin.search_fields, ("device_id", "device_name", "ip_address"))
        self.assertEqual(model_admin.list_filter, ("device_type", "status"))


class DashboardTests(TestCase):
    def setUp(self):
        self.router = Device.objects.create(
            device_id="NP-DASH-01",
            device_name="Chennai core router",
            device_type=Device.DeviceType.ROUTER,
            ip_address="10.20.0.1",
            status=Device.Status.ONLINE,
            location="Chennai",
        )
        Device.objects.create(
            device_id="NP-DASH-02",
            device_name="Bengaluru file server",
            device_type=Device.DeviceType.SERVER,
            ip_address="10.30.0.2",
            status=Device.Status.OFFLINE,
            location="Bengaluru",
        )

    def test_dashboard_shows_database_counts(self):
        response = self.client.get(reverse("devices:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_count"], 2)
        self.assertEqual(response.context["online_count"], 1)
        self.assertEqual(response.context["offline_count"], 1)
        self.assertEqual(response.context["location_count"], 2)

    def test_inventory_lists_devices_and_add_link(self):
        response = self.client.get(reverse("devices:device_list"))
        self.assertContains(response, "Chennai core router")
        self.assertContains(response, "Bengaluru file server")
        self.assertContains(response, reverse("admin:devices_device_add"))

    def test_inventory_searches_name_id_ip_and_location(self):
        for query in ("core router", "NP-DASH-01", "10.20.0.1", "Chennai"):
            with self.subTest(query=query):
                response = self.client.get(reverse("devices:device_list"), {"q": query})
                self.assertEqual(response.context["result_count"], 1)
                self.assertContains(response, "Chennai core router")
                self.assertNotContains(response, "Bengaluru file server")

    def test_inventory_filters_by_status_and_type(self):
        response = self.client.get(reverse("devices:device_list"), {"status": "Offline", "device_type": "Server"})
        self.assertEqual(response.context["result_count"], 1)
        self.assertContains(response, "Bengaluru file server")
        self.assertNotContains(response, "Chennai core router")

    def test_inventory_empty_state(self):
        Device.objects.all().delete()
        response = self.client.get(reverse("devices:device_list"))
        self.assertContains(response, "Your inventory is empty")
        self.assertEqual(response.context["result_count"], 0)

    def test_dashboard_empty_counts(self):
        Device.objects.all().delete()
        response = self.client.get(reverse("devices:dashboard"))
        self.assertEqual(response.context["total_count"], 0)
        self.assertEqual(response.context["location_count"], 0)
        self.assertContains(response, "No devices in your inventory")


class SeedCommandTests(TestCase):
    def test_seed_is_idempotent_and_has_expected_distribution(self):
        call_command("seed_devices", stdout=StringIO())
        call_command("seed_devices", stdout=StringIO())

        self.assertEqual(Device.objects.count(), 15)
        self.assertEqual(Device.objects.filter(status=Device.Status.ONLINE).count(), 11)
        self.assertEqual(Device.objects.filter(status=Device.Status.OFFLINE).count(), 4)
        self.assertEqual(Device.objects.values("location").distinct().count(), 5)
        self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.ROUTER).count(), 5)
        self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.SWITCH).count(), 5)
        self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.SERVER).count(), 5)

    def test_seed_preserves_existing_matching_and_unrelated_records(self):
        existing = Device.objects.create(
            device_id="NP-RT-001",
            device_name="Learner-managed router",
            device_type=Device.DeviceType.ROUTER,
            ip_address="10.99.0.1",
            status=Device.Status.OFFLINE,
            location="Learner lab",
        )
        extra = Device.objects.create(
            device_id="NP-CUSTOM-01",
            device_name="Custom learner device",
            device_type=Device.DeviceType.SERVER,
            ip_address="10.99.0.2",
            location="Learner lab",
        )

        call_command("seed_devices", stdout=StringIO())

        existing.refresh_from_db()
        extra.refresh_from_db()
        self.assertEqual(existing.device_name, "Learner-managed router")
        self.assertEqual(existing.ip_address, "10.99.0.1")
        self.assertEqual(existing.status, Device.Status.OFFLINE)
        self.assertTrue(Device.objects.filter(pk=extra.pk).exists())
        self.assertEqual(Device.objects.count(), 16)