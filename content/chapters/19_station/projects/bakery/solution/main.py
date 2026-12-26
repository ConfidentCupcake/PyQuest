from concurrent.futures import ThreadPoolExecutor


def bake_all(orders, bake, bakers):
    """Bake all orders at the same time."""

    def safe(order):
        try:
            return bake(order)
        except Exception:
            return None

    with ThreadPoolExecutor(bakers) as pool:
        return list(pool.map(safe, orders))
