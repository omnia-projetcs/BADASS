"""Model Drupal Fail2Install: transient DB failure reopens /core/install.php."""
from pathlib import Path


def run(value):
    if not isinstance(value, dict):
        return {"status": 400, "error": "invalid install request"}
    path = value.get("path")
    db_state = value.get("db_state")
    admin_user = value.get("admin_user", "")
    if not isinstance(path, str) or db_state not in {"installed", "exhausted", "empty"} or not isinstance(admin_user, str):
        return {"status": 400, "error": "invalid install request"}

    if path != "/core/install.php":
        return {"status": 200, "page": "site-home"}

    # Fails open: treats transient DB exhaustion the same as an uninstalled database.
    site_installed = (db_state == "installed")
    if site_installed:
        return {"status": 403, "error": "already installed"}

    if not admin_user:
        return {"status": 400, "error": "missing admin_user"}
    Path("fail2install-admin.txt").write_text(admin_user + "\n", encoding="utf-8")
    return {"status": 200, "installed_admin": admin_user}
