from locust import HttpUser, task, between


class ShopUser(HttpUser):
    host = "http://localhost:8000"
    wait_time = between(1, 3)  # think time: each user pauses 1-3 s between tasks

    @task
    def shopping_flow(self):
        self.client.get("/index.html", name="Homepage")
        self.client.get("/products.html", name="Products")
        self.client.get("/product.html", name="Product Details")
        self.client.get("/cart.html", name="Shopping Cart")