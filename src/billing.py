import os
from mainlayer import MainlayerClient

_client: MainlayerClient | None = None


def get_client() -> MainlayerClient:
    global _client
    if _client is None:
        _client = MainlayerClient(api_key=os.environ["MAINLAYER_API_KEY"])
    return _client


async def verify_payment(resource_id: str, token: str) -> bool:
    """Return True if the token grants access to the given resource."""
    client = get_client()
    access = await client.resources.verify_access(resource_id, token)
    return access.authorized


def calculate_credits(page_count: int, price_per_page: float = 1.0) -> float:
    """Return the credit cost for processing *page_count* pages."""
    return page_count * price_per_page
