"""This script imports lab devices into Infrahub using the Infrahub SDK."""

from infrahub_sdk import Config, InfrahubClientSync
from infrahub_sdk.node import InfrahubNodeSync


def main() -> None:
    """Main function to import lab devices into Infrahub."""
    # Initialize the Infrahub client
    client = InfrahubClientSync(
        address="http://172.20.10.50:8000",
        config=Config(api_token="183879c6-defd-be33-38f7-c51ac4a614f7"),
    )

    webhook_data = {
        "name": "Cisco Interface Status Change",
        "description": "Webhook to import lab devices into Infrahub",
        "url": "http://172.20.10.50:5001/webhooks",
        "event": "all",
        "node_kind": "InfraInterfaceL3",
        "validate_certificates": False,
        "shared_key": "ansible-testing",
        "branch_scope": "default_branch",
    }
    new_webhook: InfrahubNodeSync = client.create(
        kind="CoreStandardWebhook", data=webhook_data
    )
    new_webhook.save(allow_upsert=False)
    print("Webhook created successfully.")


if __name__ == "__main__":
    main()
