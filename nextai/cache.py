import frappe


def clear_all_cache_with_prefix(starts_with: str):
    if not starts_with:
        return

    cache = frappe.cache()
    pattern = cache.make_key(f"{starts_with}*")
    keys = list(cache.scan_iter(pattern))
    print("keys", starts_with, keys, len(keys))
    for k in keys:
        print("deleting", k)
        cache.delete(k)

    # redis_client = frappe.cache().redis
    # keys = redis_client.keys(f"{starts_with}*")
    # if keys:
    #     redis_client.delete(*keys)
