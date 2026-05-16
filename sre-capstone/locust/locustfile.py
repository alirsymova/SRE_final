"""
SRE Capstone — Load Testing Script
Online Boutique E-Commerce Platform
Based on Assignment 6 patterns (Irsymova Alina, SE-2408)
"""

from locust import HttpUser, task, between, events
import random
import logging

logger = logging.getLogger(__name__)

PRODUCTS = [
    "OLJCESPC7Z", "66VCHSJNUP", "1YMWWN1N4O",
    "L9ECAV7KIM", "2ZYFJ3GM2N", "0PUK6V6EV0",
    "LS4PSXUNUM", "9SIQT8TOJO", "6E92ZMYYFZ",
]

class BoutiqueUser(HttpUser):
    """
    Realistic e-commerce user — browse heavy, checkout light.
    Mirrors Assignment 6 EcommerceUser class.
    """
    wait_time = between(0.5, 2.0)
    weight = 9

    @task(5)
    def browse_homepage(self):
        self.client.get("/", name="Homepage")

    @task(4)
    def view_product(self):
        product_id = random.choice(PRODUCTS)
        self.client.get(f"/product/{product_id}", name="Product Detail")

    @task(3)
    def add_to_cart(self):
        product_id = random.choice(PRODUCTS)
        self.client.post("/cart", json={
            "product_id": product_id,
            "quantity": random.randint(1, 3)
        }, name="Add to Cart")

    @task(2)
    def view_cart(self):
        self.client.get("/cart", name="View Cart")

    @task(1)
    def checkout(self):
        self.client.post("/cart/checkout", data={
            "email": "test@sre-capstone.local",
            "street_address": "123 SRE Street",
            "zip_code": "10001",
            "city": "New York",
            "state": "NY",
            "country": "United States",
            "credit_card_number": "4432801561520454",
            "credit_card_expiration_month": "1",
            "credit_card_expiration_year": "2030",
            "credit_card_cvv": "672",
        }, name="Checkout")

    @task(1)
    def get_currencies(self):
        self.client.get("/setCurrency", name="Currency Switch")


class SpikeUser(HttpUser):
    """
    High-rate burst user — simulates traffic spike scenarios.
    Used to trigger HPA scale-out.
    """
    wait_time = between(0.05, 0.2)
    weight = 1

    @task(3)
    def browse(self):
        self.client.get("/", name="Spike - Homepage")

    @task(2)
    def product(self):
        self.client.get(f"/product/{random.choice(PRODUCTS)}", name="Spike - Product")


@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    logger.info("=" * 60)
    logger.info("SRE Capstone Load Test — Online Boutique")
    logger.info(f"Target host: {environment.host}")
    logger.info("=" * 60)


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    stats = environment.stats.total
    logger.info("=" * 60)
    logger.info("LOAD TEST COMPLETE")
    logger.info(f"  Total requests : {stats.num_requests}")
    logger.info(f"  Failures       : {stats.num_failures}")
    logger.info(f"  Avg response   : {stats.avg_response_time:.1f} ms")
    logger.info(f"  RPS            : {stats.current_rps:.1f}")
    logger.info(f"  Error rate     : {stats.fail_ratio*100:.2f}%")
    logger.info("=" * 60)
