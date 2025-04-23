"""This script imports lab devices into Infrahub using the Infrahub SDK."""

import os

from infrahub_sdk import Config, InfrahubClientSync
from infrahub_sdk.node import InfrahubNodeSync


def main() -> None:
    """Main function to import lab devices into Infrahub."""
    # Initialize the Infrahub client
    client = InfrahubClientSync(
        address=os.environ.get("INFRAHUB_ADDRESS", "http://localhost:8000"),
        config=Config(api_token=os.environ.get("INFRAHUB_API_TOKEN")),
    )

    # Create the Site
    us_of_a = client.get(kind="LocationCountry", hfid="United States of America")
    site = {
        "display_label": "iad1",
        "city": "Washington D.C.",
        "name": "iad1",
        "parent": us_of_a,
        "contact": "Brett Lykins",
    }
    iad1: InfrahubNodeSync = client.create(kind="LocationSite", data=site)
    iad1.save(allow_upsert=True)
    print("Created IAD1 site successfully.")

    # Create the Org/ASN
    org = {"name": "Brett-Mega-Awesome-Corp"}
    brett_org: InfrahubNodeSync = client.create(kind="OrganizationProvider", data=org)
    brett_org.save(allow_upsert=True)
    print("Created Org successfully.")

    asn = {
        "asn": {"value": 64545},
        "name": {"value": "AS64545"},
        "description": {"value": "AS64545 for Brett-Mega-Awesome-Corp CE Devices"},
        "organization": brett_org,
    }
    iad1_asn: InfrahubNodeSync = client.create(kind="InfraAutonomousSystem", data=asn)
    iad1_asn.save(allow_upsert=True)
    print("Created ASN successfully.")

    # Create the IPs
    ip_addresses = [{"address": "10.10.10.101/32"}, {"address": "10.10.10.102/32"}]
    for ip in ip_addresses:
        new_ip = client.create(kind="IpamIPAddress", data=ip)
        new_ip.save(allow_upsert=True)
    print("Created IP addresses successfully.")

    # Create the tags
    tags = ["webinar_event_driven", "brett_lab_devices"]
    for tag in tags:
        new_tag = client.create(kind="BuiltinTag", data={"name": tag})
        new_tag.save(allow_upsert=True)
    our_tags = client.filters(kind="BuiltinTag", name__values=tags)
    print("Created tags successfully.")

    # Define the lab devices to be imported
    lab_devices = [
        {
            "name": "iad1-ce1",
            "description": "Washington - Customer Edge 1",
            "type": "IOSv",
            "role": "cpe",
            "status": "active",
            "primary_address": client.get(
                kind="IpamIPAddress", address__value="10.10.10.101/32"
            ),
            "tags": our_tags,
            "asn": iad1_asn,
            "platform": client.get(kind="InfraPlatform", hfid="Cisco IOS"),
            "site": iad1,
        },
        {
            "name": "iad1-ce2",
            "description": "Washington - Customer Edge 2",
            "type": "IOSv",
            "role": "cpe",
            "status": "active",
            "primary_address": client.get(
                kind="IpamIPAddress", address__value="10.10.10.102/32"
            ),
            "tags": our_tags,
            "asn": iad1_asn,
            "platform": client.get(kind="InfraPlatform", hfid="Cisco IOS"),
            "site": iad1,
        },
    ]

    # Import each lab device into Infrahub
    for device in lab_devices:
        new_device: InfrahubNodeSync = client.create(kind="InfraDevice", data=device)
        new_device.save(allow_upsert=True)
    print("Lab devices created successfully.")

    interfaces = [
        {
            "name": "GigabitEthernet0/1",
            "description": "GigabitEthernet0/1",
            "device": client.get(kind="InfraDevice", hfid="iad1-ce1"),
            "enabled": True,
            "speed": 1000,
            "status": "active",
            "ip_addresses": [
                client.get(kind="IpamIPAddress", address__value="10.10.10.101/32")
            ],
        },
        {
            "name": "GigabitEthernet0/1",
            "description": "GigabitEthernet0/1",
            "device": client.get(kind="InfraDevice", hfid="iad1-ce2"),
            "enabled": True,
            "speed": 1000,
            "status": "active",
            "ip_addresses": [
                client.get(kind="IpamIPAddress", address__value="10.10.10.102/32")
            ],
        },
    ]
    for interface in interfaces:
        new_interface: InfrahubNodeSync = client.create(
            kind="InfraInterfaceL3", data=interface
        )
        new_interface.save(allow_upsert=True)
    print("Lab device interfaces created successfully.")

    print("Lab devices fully imported successfully.")


if __name__ == "__main__":
    main()
