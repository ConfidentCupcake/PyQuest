from urllib.parse import parse_qs, urlencode, urlsplit, urlunsplit


def parts(url):
    """Host, path and query of an address."""
    found = urlsplit(url)
    query = {name: values[0] for name, values in parse_qs(found.query).items()}
    return {"host": found.hostname, "path": found.path, "query": query}


def with_page(url, page):
    """The same address with another page."""
    found = urlsplit(url)
    query = parse_qs(found.query)
    query["page"] = [str(page)]
    return urlunsplit(found._replace(query=urlencode(query, doseq=True)))


def is_safe(url):
    """Is the connection encrypted?"""
    return urlsplit(url).scheme == "https"
