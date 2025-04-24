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

    webhook_data = {
        "name": "Cisco Interface Status Change",
        "description": "Webhook for Cisco Interface Status Change",
        "url": "http://172.20.10.50:5001/webhooks",
        "event": "infrahub.node.updated",
        "node_kind": "InfraInterfaceL3",
        "validate_certificates": False,
        "shared_key": "supersecretkey",
        "branch_scope": "default_branch",
    }
    new_webhook: InfrahubNodeSync = client.create(
        kind="CoreStandardWebhook", data=webhook_data
    )
    new_webhook.save(allow_upsert=True)
    print("Webhook created successfully.")


if __name__ == "__main__":
    main()
