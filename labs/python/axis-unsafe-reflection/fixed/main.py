"""Restrict SOAP/XML-RPC dispatch to explicitly published service methods."""


class PublicEchoService:
    def echo(self, arg):
        return "ECHO:" + arg


PUBLISHED = {
    ("PublicEchoService", "echo"): lambda arg: PublicEchoService().echo(arg),
}


def run(value):
    if not isinstance(value, dict):
        return {"status": 400, "error": "invalid soap call"}
    service = value.get("service")
    method = value.get("method")
    arg = value.get("arg")
    if not isinstance(service, str) or not isinstance(method, str) or not isinstance(arg, str):
        return {"status": 400, "error": "invalid soap call"}

    handler = PUBLISHED.get((service, method))
    if handler is None:
        return {"status": 403, "error": "service method not allowed"}
    return {"status": 200, "result": handler(arg)}
