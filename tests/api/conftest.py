import os

import pytest

from clients.product_client import ProductsClient


@pytest.fixture
def client():
    return ProductsClient(os.environ['BASE_URL'])