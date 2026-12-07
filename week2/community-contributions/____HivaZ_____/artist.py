
import base64
import requests
from io import BytesIO
from PIL import Image


def artist(prompt, account_id, api_token):
    url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{account_id}/ai/run/@cf/black-forest-labs/flux-1-schnell"
    )

    headers = {
        "Authorization": f"Bearer {api_token}"
    }

    response = requests.post(
        url,
        headers=headers,
        json={"prompt": prompt},
        timeout=120
    )

    response.raise_for_status()

    result = response.json()

    image_data = result["result"]["image"]
    image_bytes = base64.b64decode(image_data)

    return Image.open(BytesIO(image_bytes)).convert("RGB")
