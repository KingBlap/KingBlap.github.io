"""AllDebrid PIN sign-in for the standalone KingBlap installer."""

import json
import re
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

import xbmc


_API = "https://api.alldebrid.com"
_POLL_INTERVAL = 5
_MAX_PIN_LIFETIME = 600
_REQUEST_TIMEOUT = 8
_MAX_RESPONSE_BYTES = 65536
_TEMPORARY_HTTP_ERRORS = {429, 500, 502, 503, 504}


class AllDebridLoginError(RuntimeError):
    """A sign-in error safe to display in Kodi."""


class _ServiceUnavailable(AllDebridLoginError):
    pass


class _KeyRejected(AllDebridLoginError):
    pass


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, new_url):
        return None


_OPENER = build_opener(_NoRedirect())


def _request(path, *, form=None, key=None, timeout=_REQUEST_TIMEOUT):
    headers = {"Accept": "application/json", "User-Agent": "KingBlap Private Installer"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    data = urlencode(form).encode("ascii") if form is not None else None
    try:
        request = Request(_API + path, data=data, headers=headers)
        with _OPENER.open(request, timeout=timeout) as response:
            body = response.read(_MAX_RESPONSE_BYTES + 1)
    except HTTPError as error:
        if key and error.code in (401, 403):
            raise _KeyRejected("AllDebrid rejected the saved key.") from None
        if error.code in _TEMPORARY_HTTP_ERRORS:
            raise _ServiceUnavailable("AllDebrid is temporarily unavailable. Try again.") from None
        raise AllDebridLoginError("AllDebrid could not confirm sign-in. Try again.") from None
    except OSError:
        raise _ServiceUnavailable("Could not reach AllDebrid. Check your connection and try again.") from None

    if len(body) > _MAX_RESPONSE_BYTES:
        raise AllDebridLoginError("AllDebrid returned an invalid sign-in response.")
    try:
        payload = json.loads(body)
    except ValueError:
        raise AllDebridLoginError("AllDebrid returned an invalid sign-in response.") from None

    if not isinstance(payload, dict):
        raise AllDebridLoginError("AllDebrid returned an invalid sign-in response.")
    if payload.get("status") != "success":
        error = payload.get("error")
        code = error.get("code") if isinstance(error, dict) else None
        if key and code in ("AUTH_BAD_APIKEY", "AUTH_MISSING_APIKEY", "AUTH_BLOCKED", "AUTH_USER_BANNED"):
            raise _KeyRejected("AllDebrid rejected the saved key.")
        if code in ("PIN_EXPIRED", "PIN_INVALID"):
            raise AllDebridLoginError("The AllDebrid code expired or is no longer valid. Try again.")
        raise AllDebridLoginError("AllDebrid could not confirm sign-in. Try again.")
    result = payload.get("data")
    if not isinstance(result, dict):
        raise AllDebridLoginError("AllDebrid returned an invalid sign-in response.")
    return result


def validate_saved(key):
    """Return the verified account, or None if its stored key was rejected."""
    if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9._~+/=-]{1,512}", key):
        return None
    try:
        account = _request("/v4/user", key=key).get("user")
    except _KeyRejected:
        return None
    except AllDebridLoginError:
        raise
    except Exception:
        raise AllDebridLoginError("AllDebrid could not verify the account. Try again.") from None
    username = account.get("username") if isinstance(account, dict) else None
    if not isinstance(username, str) or not username.strip():
        raise AllDebridLoginError("AllDebrid could not verify the account. Try again.")
    return {"key": key, "username": username.strip()}


def _cancelled(dialog, monitor):
    return monitor.abortRequested() or dialog.iscanceled()


def _await_approval(dialog, monitor, pin, check, lifetime):
    message = f"Open alldebrid.com/pin in a browser. Enter this code: {pin}"
    dialog.create("Sign in to AllDebrid", message)
    deadline = time.monotonic() + lifetime
    next_poll = time.monotonic()
    while not _cancelled(dialog, monitor):
        now = time.monotonic()
        remaining = deadline - now
        if remaining <= 0:
            break
        dialog.update(int(100 * (lifetime - remaining) / lifetime), message)
        if now < next_poll:
            if monitor.waitForAbort(min(0.25, next_poll - now, remaining)):
                return None
            continue

        try:
            result = _request(
                "/v4/pin/check",
                form={"pin": pin, "check": check},
                timeout=min(_REQUEST_TIMEOUT, remaining),
            )
        except _ServiceUnavailable:
            next_poll = time.monotonic() + _POLL_INTERVAL
            continue
        if _cancelled(dialog, monitor):
            return None
        if result.get("activated") is True:
            return result.get("apikey", "")
        next_poll = time.monotonic() + _POLL_INTERVAL
    if _cancelled(dialog, monitor):
        return None
    raise AllDebridLoginError("The AllDebrid code expired. Try again.")


def sign_in(dialog):
    """Use a Kodi DialogProgress and return an approved key and username in memory."""
    try:
        monitor = xbmc.Monitor()
        if monitor.abortRequested():
            return None
        code = _request("/v4.1/pin/get")
        if monitor.abortRequested():
            return None
        pin, check = code.get("pin"), code.get("check")
        if not isinstance(pin, str) or not re.fullmatch(r"[A-Za-z0-9]{1,16}", pin):
            raise AllDebridLoginError("AllDebrid did not send a valid sign-in code. Try again.")
        if not isinstance(check, str) or not re.fullmatch(r"[A-Za-z0-9_.~-]{1,512}", check):
            raise AllDebridLoginError("AllDebrid did not send a valid sign-in code. Try again.")
        lifetime = min(int(code.get("expires_in", _MAX_PIN_LIFETIME)), _MAX_PIN_LIFETIME)
        if lifetime <= 0:
            raise AllDebridLoginError("The AllDebrid code expired. Try again.")

        try:
            key = _await_approval(dialog, monitor, pin, check, lifetime)
            if key is None:
                return None
            account = validate_saved(key)
            if _cancelled(dialog, monitor):
                return None
            if account is None:
                raise AllDebridLoginError("AllDebrid could not verify the account. Try again.")
            return account
        finally:
            dialog.close()
    except AllDebridLoginError:
        raise
    except Exception:
        raise AllDebridLoginError("AllDebrid sign-in could not finish. Try again.") from None
