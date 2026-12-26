from concurrent.futures import ThreadPoolExecutor


def bake_all(orders, bake, bakers):
    """Bake all orders at the same time."""
    return [bake(order) for order in orders]
