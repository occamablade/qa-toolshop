import logging
import os

import requests
from dotenv import load_dotenv

logger = logging.getLogger(__name__)
load_dotenv()

def test_get_products():
    response = requests.get(f"{os.environ['BASE_URL']}/products",
                            timeout=5)
    assert response.status_code == 200, response.text

    data = response.json()['data']

    assert isinstance(data, list)
    assert data, "Expected at least one product"

    for product in data:
  
        assert isinstance(product['price'], float | int)
        assert isinstance(product['name'], str)
        assert isinstance(product['brand'], dict)