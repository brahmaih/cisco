from django.core.management.base import BaseCommand

from devices.models import Device


DEVICES = [
    ("RTR-CHN-001", "Chennai Core Router", "Router", "10.20.1.1", "Online", "Chennai"),
    ("RTR-BLR-002", "Bengaluru Edge Router", "Router", "10.20.2.1", "Online", "Bengaluru"),
    ("RTR-HYD-003", "Hyderabad Distribution Router", "Router", "10.20.3.1", "Offline", "Hyderabad"),
    ("RTR-CBE-004", "Coimbatore Branch Router", "Router", "10.20.4.1", "Online", "Coimbatore"),
    ("RTR-MUM-005", "Mumbai Gateway Router", "Router", "10.20.5.1", "Online", "Mumbai"),
    ("SW-CHN-001", "Chennai Access Switch", "Switch", "10.30.1.10", "Online", "Chennai"),
    ("SW-BLR-002", "Bengaluru Access Switch", "Switch", "10.30.2.10", "Online", "Bengaluru"),
    ("SW-HYD-003", "Hyderabad Core Switch", "Switch", "10.30.3.10", "Offline", "Hyderabad"),
    ("SW-CBE-004", "Coimbatore Access Switch", "Switch", "10.30.4.10", "Online", "Coimbatore"),
    ("SW-MUM-005", "Mumbai Distribution Switch", "Switch", "10.30.5.10", "Offline", "Mumbai"),
    ("SRV-CHN-001", "Chennai Application Server", "Server", "10.40.1.20", "Online", "Chennai"),
    ("SRV-BLR-002", "Bengaluru Database Server", "Server", "10.40.2.20", "Online", "Bengaluru"),
    ("SRV-HYD-003", "Hyderabad Monitoring Server", "Server", "10.40.3.20", "Online", "Hyderabad"),
    ("SRV-CBE-004", "Coimbatore File Server", "Server", "10.40.4.20", "Offline", "Coimbatore"),
    ("SRV-MUM-005", "Mumbai Backup Server", "Server", "10.40.5.20", "Online", "Mumbai"),
]


class Command(BaseCommand):
    help = "Seed the NetPulse inventory without modifying existing records"

    def handle(self, *args, **options):
        created = 0
        existing = 0

        for device_id, name, device_type, ip_address, status, location in DEVICES:
            _, was_created = Device.objects.get_or_create(
                device_id=device_id,
                defaults={
                    "device_name": name,
                    "device_type": device_type,
                    "ip_address": ip_address,
                    "status": status,
                    "location": location,
                },
            )
            created += int(was_created)
            existing += int(not was_created)

        self.stdout.write(self.style.SUCCESS(f"Created: {created}"))
        self.stdout.write(f"Existing: {existing}")
        self.stdout.write(f"Current total: {Device.objects.count()}\n")
