"""Validate a GIPTV account before downloading a private Kodi build."""

import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

import xbmcgui


class ConnectionError(Exception):
    """The provider could not verify the account on this attempt."""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        return None


def _provider_address(server):
    if any(ord(character) < 33 or ord(character) == 127 for character in server):
        return None
    if "://" not in server:
        server = "https://" + server
    try:
        parsed = urlsplit(server)
        port = parsed.port
    except ValueError:
        return None
    if (
        parsed.scheme not in ("http", "https")
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.path.rstrip("/")
        or parsed.query
        or parsed.fragment
        or "\\" in parsed.netloc
        or "%" in parsed.netloc
        or port == 0
    ):
        return None
    return "{}://{}".format(parsed.scheme, parsed.netloc)


def _check_login(server, username, password):
    query = urlencode({"username": username, "password": password})
    try:
        request = Request(
            "{}/player_api.php?{}".format(server, query),
            headers={
                "Accept": "application/json",
                "Cache-Control": "no-store",
                "User-Agent": "Kodi-GIPTV/1.0",
            },
        )
        with build_opener(_NoRedirect()).open(request, timeout=12) as response:
            raw = response.read(128 * 1024 + 1)
    except HTTPError as error:
        if 300 <= error.code < 400:
            raise ConnectionError("The provider redirected the sign-in. Use its final server address.") from None
        if error.code in (401, 403):
            return "The provider rejected this GIPTV sign-in."
        raise ConnectionError("The GIPTV provider returned an error.") from None
    except (URLError, OSError, ValueError):
        raise ConnectionError("Could not connect to the GIPTV provider.") from None

    if len(raw) > 128 * 1024:
        raise ConnectionError("The GIPTV provider returned an unexpected sign-in response.")
    try:
        payload = json.loads(raw)
    except (UnicodeError, ValueError):
        raise ConnectionError("The GIPTV provider returned an unreadable sign-in response.") from None
    account = payload.get("user_info") if isinstance(payload, dict) else None
    if not isinstance(account, dict):
        raise ConnectionError("The server did not return GIPTV account information.")
    if account.get("auth") not in (1, "1"):
        return "The provider rejected this GIPTV sign-in."
    if str(account.get("status") or "active").strip().casefold() != "active":
        return "The GIPTV account is inactive."
    return None


def validate_saved(server, username, password):
    """Recheck a local login. Invalid credentials and connection failures differ."""
    if not all(isinstance(value, str) and value.strip() for value in (server, username, password)):
        return None
    server = _provider_address(server.strip())
    if not server:
        return None
    username, password = username.strip(), password.strip()
    if _check_login(server, username, password):
        return None
    return {"server": server, "username": username, "password": password}


def sign_in(dialog):
    """Return only an approved account, or None when the installer cancels."""
    while True:
        address = dialog.input("Magnolia server address", "", xbmcgui.INPUT_ALPHANUM).strip()
        if not address:
            return None
        server = _provider_address(address)
        if not server:
            if dialog.yesno("Magnolia sign-in", "Enter your Magnolia server address without a username, password or path. Try again?"):
                continue
            return None
        if server.startswith("http://") and not dialog.yesno(
            "Magnolia unencrypted connection",
            "This HTTP provider address sends the password without encryption. Continue?",
        ):
            continue
        username = dialog.input("Magnolia username", "", xbmcgui.INPUT_ALPHANUM).strip()
        if not username:
            return None
        password = dialog.input("Magnolia password", "", xbmcgui.INPUT_ALPHANUM, xbmcgui.ALPHANUM_HIDE_INPUT).strip()
        if not password:
            return None
        try:
            error = _check_login(server, username, password)
        except ConnectionError as exc:
            error = str(exc)
        if error is None:
            return {"server": server, "username": username, "password": password}
        if not dialog.yesno("Magnolia sign-in", error + " Try again?"):
            return None
