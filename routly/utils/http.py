from routly.http import Request


def get_client_ip(request: Request) -> str:
    """Extracts the client IP address from X-Forwarded-For or WSGI remote addr."""
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client_addr or "127.0.0.1"
