from io import StringIO

from django.contrib import admin
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Device


class DeviceModelAndAdminTests(TestCase):
    def setUp(self):
        self.device = Device.objects.create(
            device_id="RTR-TEST-001",
            device_name="Test Router",
            device_type=Device.DeviceType.ROUTER,
            ip_address="10.0.0.1",
            location="Chennai",
        )

    def test_default_status_and_string(self):
        self.assertEqual(self.device.status, Device.Status.ONLINE)
        self.assertEqual(str(self.device), "RTR-TEST-001 - Test Router")

    def test_unique_device_id(self):
        with self.assertRaises(Exception):
            Device.objects.create(
                device_id="RTR-TEST-001",
                device_name="Duplicate",
                device_type=Device.DeviceType.SWITCH,
                ip_address="10.0.0.2",
                location="Mumbai",
            )

    def test_device_is_registered_in_admin(self):
        self.assertIn(Device, admin.site._registry)


class DeviceViewTests(TestCase):
    def setUp(self):
        Device.objects.create(device_id="RTR-001", device_name="Core Router", device_type="Router", ip_address="10.0.0.1", status="Online", location="Chennai")
        Device.objects.create(device_id="SW-001", device_name="Access Switch", device_type="Switch", ip_address="10.0.0.2", status="Offline", location="Bengaluru")

    def test_dashboard_counts(self):
        response = self.client.get(reverse("devices:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total"], 2)
        self.assertEqual(response.context["online"], 1)
        self.assertEqual(response.context["offline"], 1)
        self.assertEqual(response.context["locations"], 2)

    def test_inventory_search_and_filters(self):
        response = self.client.get(reverse("devices:device_list"), {"search": "router", "device_type": "Router", "status": "Online"})
        self.assertContains(response, "Core Router")
        self.assertNotContains(response, "Access Switch")

    def test_empty_inventory_state(self):
        Device.objects.all().delete()
        response = self.client.get(reverse("devices:device_list"))
        self.assertContains(response, "No devices match")

    def test_add_device_link_reverses_admin_add_url(self):
        response = self.client.get(reverse("devices:dashboard"))
        self.assertContains(response, reverse("admin:devices_device_add"))


class SeedCommandTests(TestCase):
    def test_seed_is_idempotent_and_preserves_existing_record(self):
        existing = Device.objects.create(
            device_id="RTR-CUSTOM-001",
            device_name="Learner Router",
            device_type="Router",
            ip_address="10.99.0.1",
            status="Offline",
            location="Pune",
        )

        call_command("seed_devices", stdout=StringIO())
        call_command("seed_devices", stdout=StringIO())

        existing.refresh_from_db()
        self.assertEqual(existing.device_name, "Learner Router")
        self.assertEqual(existing.status, "Offline")
        self.assertEqual(Device.objects.count(), 16)

    def test_seeded_counts_and_filters(self):
        call_command("seed_devices", stdout=StringIO())

        self.assertEqual(Device.objects.count(), 15)
        self.assertEqual(Device.objects.filter(status="Online").count(), 11)
        self.assertEqual(Device.objects.filter(status="Offline").count(), 4)
        self.assertEqual(Device.objects.values("location").distinct().count(), 5)
        self.assertEqual(Device.objects.filter(device_type="Router").count(), 5)
