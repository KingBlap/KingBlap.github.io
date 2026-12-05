"""Authorize the existing private build catalog without putting secrets in Kodi URLs."""

import hashlib
import json
import re
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree

import xbmc
import xbmcaddon
import xbmcgui
import xbmcvfs

from . import alldebrid_login, giptv_login


USER_AGENT = "KingBlap-Wizard/1.0.89 Kodi"
SESSION_PROPERTY = "plugin.program.kingblapwizard.private_session"
MAGNOLIA_FIELDS = ("server", "username", "password")


class AccessDenied(ValueError):
    """The private build service rejected or expired authorization."""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        return None


_opener = build_opener(_NoRedirect())


def open_request(request, timeout):
    return _opener.open(request, timeout=timeout)


def _post(url, payload):
    headers = {
        "User-Agent": USER_AGENT,
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Cache-Control": "no-store",
    }
    limit = 64 * 1024
    request = Request(url, json.dumps(payload).encode("utf-8"), headers, method="POST")
    try:
        with open_request(request, 35) as response:
            data = response.read(limit + 1)
    except HTTPError as error:
        if error.code in (401, 403):
            raise AccessDenied("Private sign-in was refused. Check the access code and both accounts.") from None
        if error.code == 429:
            raise ValueError("Too many private sign-in attempts. Wait before retrying.") from None
        raise ValueError("The KingBlap private sign-in service could not validate this request.") from None
    except OSError:
        raise ValueError("Could not reach the KingBlap private sign-in service.") from None
    if len(data) <= limit:
        try:
            result = json.loads(data)
            if isinstance(result, dict):
                return result
        except (UnicodeError, ValueError):
            pass
    raise ValueError("The KingBlap private sign-in service returned an invalid response.")


def settings_at(path):
    try:
        settings = ElementTree.parse(path).getroot()
    except (OSError, ElementTree.ParseError):
        return {}
    return {setting.get("id"): setting.text or "" for setting in settings.findall("setting")}


def _stored_accounts(addon, data_root):
    giptv = {name: addon.getSetting("magnolia_" + name) for name in MAGNOLIA_FIELDS}
    if not any(giptv.values()):
        values = settings_at(Path(data_root) / "plugin.video.giptv" / "settings.xml")
        giptv = {name: values.get(name, "") for name in MAGNOLIA_FIELDS}
    key = addon.getSetting("alldebrid_key")
    username = addon.getSetting("alldebrid_username")
    if not key:
        values = settings_at(Path(data_root) / "script.module.acctmgr" / "settings.xml")
        key = values.get("alldebrid.token", "")
        username = values.get("alldebrid.username", "")
    return {"key": key, "username": username}, giptv


def _fingerprint(base, code, alldebrid, giptv):
    data = [base, code, alldebrid["key"], *(giptv[name] for name in MAGNOLIA_FIELDS)]
    return hashlib.sha256(json.dumps(data, separators=(",", ":")).encode("utf-8")).hexdigest()


def clear():
    xbmcgui.Window(10000).clearProperty(SESSION_PROPERTY)


def _wait_for_wizard_settings(addon_id):
    """Wait for Kodi's native save-and-close before writing through the add-on API."""
    deadline = time.monotonic() + 2
    while (
        xbmc.getCondVisibility("Window.IsActive(addonsettings)")
        and xbmcgui.Window(10140).getProperty("Addon.ID") == addon_id
    ):
        if time.monotonic() >= deadline:
            raise ValueError("Close KingBlap Wizard settings and try linking AllDebrid again.")
        if xbmc.Monitor().waitForAbort(0.1):
            return False
    return True


def link_all_debrid(addon):
    """Link AllDebrid separately from the private catalog requirements."""
    addon_id = addon.getAddonInfo("id")
    if not _wait_for_wizard_settings(addon_id):
        return None
    try:
        account = alldebrid_login.sign_in(xbmcgui.DialogProgress())
    except alldebrid_login.AllDebridLoginError as error:
        raise ValueError(str(error)) from None
    if account is None or not _wait_for_wizard_settings(addon_id):
        return None

    addon = xbmcaddon.Addon(addon_id)
    profile = Path(xbmcvfs.translatePath(addon.getAddonInfo("profile"))) / "settings.xml"
    updates = {"alldebrid_" + field: account[field] for field in ("username", "key")}
    previous = {setting: addon.getSetting(setting) for setting in updates}
    try:
        for setting, value in updates.items():
            addon.setSetting(setting, value)
            if addon.getSetting(setting) != value:
                raise ValueError("Kodi did not save the linked account.")
        persisted = settings_at(profile)
        if any(persisted.get(setting) != value for setting, value in updates.items()):
            raise ValueError("Kodi did not save the linked account to the profile.")
    except (OSError, RuntimeError, ValueError):
        for setting, value in previous.items():
            try:
                addon.setSetting(setting, value)
            except (OSError, RuntimeError, ValueError):
                pass
        raise ValueError("Kodi could not save the AllDebrid link. Try again.") from None
    clear()
    return account


def _cached(window, fingerprint):
    try:
        session = json.loads(window.getProperty(SESSION_PROPERTY))
        if (
            session["fingerprint"] == fingerprint
            and time.monotonic() < session["expires"]
            and isinstance(session["ticket"], str)
            and re.fullmatch(r"[A-Za-z0-9._~-]{8,4096}", session["ticket"])
        ):
            return session["ticket"]
    except (KeyError, TypeError, ValueError):
        pass
    return None


def authorize(addon, data_root, base, trusted_base, code):
    """Return the ticket and local account settings to apply after verification."""
    address = urlsplit(base)
    trusted = urlsplit(trusted_base)
    if address.scheme != "https" or (address.hostname, address.port or 443) != (
        trusted.hostname, trusted.port or 443
    ):
        raise ValueError("Use the official KingBlap service address to sign in to private builds.")
    alldebrid, magnolia = _stored_accounts(addon, data_root)
    window = xbmcgui.Window(10000)
    fingerprint = _fingerprint(base, code, alldebrid, magnolia)
    ticket = _cached(window, fingerprint)
    if ticket:
        return ticket, alldebrid, magnolia

    if not all(magnolia.values()):
        raise ValueError("Enter your Magnolia server, username, and password in Wizard settings.")
    provider = giptv_login._provider_address(magnolia["server"].strip())
    if not provider:
        raise ValueError("Enter a valid Magnolia server address in Wizard settings.")
    # The trusted Worker validates Magnolia with the provider. Kodi needs only
    # the normalized local settings; it does not make another password request.
    magnolia["server"] = provider
    policy = _post(base + "/v1/account-policy", {})
    if policy.get("accountSetup") != 1 or policy.get("mode") != "catalog":
        raise ValueError("The KingBlap service does not support verified private build sign-in yet.")

    try:
        alldebrid = alldebrid_login.validate_saved(alldebrid["key"])
        if alldebrid is None:
            alldebrid = alldebrid_login.sign_in(xbmcgui.DialogProgress())
    except alldebrid_login.AllDebridLoginError as error:
        raise ValueError(str(error)) from None
    if alldebrid is None:
        return None
    result = _post(base + "/v1/session", {
        "code": code,
        "accountSetup": 1,
        "alldebrid": {"key": alldebrid["key"]},
        "giptv": magnolia,
    })
    ticket = result.get("ticket")
    lifetime = result.get("expiresInSeconds")
    if (
        result.get("accountSetup") != 1
        or not isinstance(ticket, str)
        or not re.fullmatch(r"[A-Za-z0-9._~-]{8,4096}", ticket)
        or type(lifetime) is not int
        or not 1 <= lifetime <= 300
    ):
        raise ValueError("The KingBlap service did not return a valid private build session.")

    for name, value in magnolia.items():
        addon.setSetting("magnolia_" + name, value)
    for name in ("key", "username"):
        addon.setSetting("alldebrid_" + name, alldebrid[name])
    window.setProperty(SESSION_PROPERTY, json.dumps({
        "fingerprint": _fingerprint(base, code, alldebrid, magnolia),
        "expires": time.monotonic() + min(295, max(1, lifetime - 5)),
        "ticket": ticket,
    }, separators=(",", ":")))
    return ticket, alldebrid, magnolia
