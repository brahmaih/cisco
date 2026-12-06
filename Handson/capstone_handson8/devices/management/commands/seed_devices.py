from django.core.management.base import BaseCommand

from devices.models import Device


DEVICES = [
    ("NP-RT-001", "Chennai Core Router", "Router", "10.10.1.1", "Online", "Chennai"),
    ("NP-RT-002", "Bengaluru Edge Router", "Router", "10.20.1.1", "Online", "Bengaluru"),
    ("NP-RT-003", "Hyderabad Branch Router", "Router", "10.30.1.1", "Online", "Hyderabad"),
    ("NP-RT-004", "Coimbatore WAN Router", "Router", "10.40.1.1", "Offline", "Coimbatore"),
    ("NP-RT-005", "Mumbai Gateway Router", "Router", "10.50.1.1", "Online", "Mumbai"),
    ("NP-SW-001", "Chennai Distribution Switch", "Switch", "10.10.2.10", "Online", "Chennai"),
    ("NP-SW-002", "Bengaluru Access Switch", "Switch", "10.20.2.10", "Online", "Bengaluru"),
    ("NP-SW-003", "Hyderabad Core Switch", "Switch", "10.30.2.10", "Offline", "Hyderabad"),
    ("NP-SW-004", "Coimbatore Floor Switch", "Switch", "10.40.2.10", "Online", "Coimbatore"),
    ("NP-SW-005", "Mumbai Datacenter Switch", "Switch", "10.50.2.10", "Online", "Mumbai"),
    ("NP-SRV-001", "Chennai Monitoring Server", "Server", "10.10.3.20", "Online", "Chennai"),
    ("NP-SRV-002", "Bengaluru Application Server", "Server", "10.20.3.20", "Offline", "Bengaluru"),
    ("NP-SRV-003", "Hyderabad Database Server", "Server", "10.30.3.20", "Online", "Hyderabad"),
    ("NP-SRV-004", "Coimbatore Backup Server", "Server", "10.40.3.20", "Online", "Coimbatore"),
    ("NP-SRV-005", "Mumbai Analytics Server", "Server", "10.50.3.20", "Offline", "Mumbai"),
]


class Command(BaseCommand):
    help = "Create the 15 NetPulse sample devices without changing existing records."

    def handle(self, *args, **options):
        created_count = 0
        for device_id, name, device_type, ip, status, location in DEVICES:
            _, created = Device.objects.get_or_create(
                device_id=device_id,
                defaults={
                    "device_name": name,
                    "device_type": device_type,
                    "ip_address": ip,
                    "status": status,
                    "location": location,
                },
            )
            created_count += int(created)

        current_count = Device.objects.count()
        self.stdout.write(
            self.style.SUCCESS(
                f"Seed complete: {created_count} created, "
                f"{len(DEVICES) - created_count} already existed, "
                f"{current_count} devices currently in inventory."
            )
        )