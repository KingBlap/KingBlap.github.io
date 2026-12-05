"""Apply verified accounts to the Wizard's existing transactional install stage."""

from contextlib import closing
import json
import shutil
import sqlite3
import time
from pathlib import Path
from xml.etree import ElementTree

import xbmcaddon
import xbmcgui
import xbmcvfs

from .account_gate import MAGNOLIA_FIELDS, settings_at
from .giptv_login import _provider_address


GIPTV = "plugin.video.giptv"
PVR_EXPORT_FILES = ("playlist.m3u8", "epg.xml", "sync_state.json")
NATIVE_DEBRID_ADDONS = {"plugin.video.forge": "forge", "plugin.video.gears": "gears"}
PROFILE_FIELDS = (*MAGNOLIA_FIELDS, "epg_url")
ACCOUNT_MANAGER = "script.module.acctmgr"
COSMOS = "plugin.video.cosmos"
GEARS = "plugin.video.gears"
RESOLVEURL = "script.module.resolveurl"
MANAGED_ALLDEBRID_ADDONS = {
    ACCOUNT_MANAGER: "Account Manager",
    "script.module.myaccounts": "My Accounts",
    RESOLVEURL: "ResolveURL (including Absolution, Homelander and Mad Titan Sports)",
    COSMOS: "Cosmos",
    "plugin.video.forge": "Forge",
    GEARS: "The Gears",
    "plugin.video.genocide": "Genocide",
    "plugin.video.otaku": "Otaku",
    "plugin.video.prism": "Prism",
    "plugin.video.thechains": "The Chains",
    "plugin.video.zoro": "Zoro",
}
ACCOUNT_MANAGER_AD_TARGETS = {
    GEARS, RESOLVEURL, "plugin.video.genocide", "plugin.video.otaku",
    "plugin.video.prism", "plugin.video.thechains",
}
ALLDEBRID_BOOLEAN_FIELDS = {
    "AllDebridResolver_enabled", "ad_auth_done", "ad_enabled",
    "alldebrid.enable", "alldebrid.enabled", "debrid_use_ad",
}


def same_tv_login(data_root, magnolia):
    values = settings_at(Path(data_root) / GIPTV / "settings.xml")
    return (
        _provider_address(values.get("server", "").strip()) == magnolia["server"]
        and values.get("username") == magnolia["username"]
        and values.get("password") == magnolia["password"]
    )


def _apply_settings(path, values, clear=()):
    try:
        root = ElementTree.parse(path).getroot()
    except FileNotFoundError:
        root = ElementTree.Element("settings", version="4")
    except ElementTree.ParseError:
        raise ValueError("The private build contains unreadable account settings.") from None
    elements = {}
    for entry in list(root):
        if entry.tag != "setting":
            continue
        setting_id = entry.get("id")
        if setting_id in clear or setting_id in elements:
            root.remove(entry)
        else:
            elements[setting_id] = entry
    for setting_id, value in values.items():
        entry = elements.get(setting_id)
        if entry is None:
            entry = ElementTree.SubElement(root, "setting", id=setting_id)
        entry.attrib.pop("default", None)
        entry.text = value
    path.parent.mkdir(parents=True, exist_ok=True)
    ElementTree.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def _apply_magnolia(staged, active, magnolia, current_guide):
    local = active / GIPTV
    target = staged / GIPTV
    same = same_tv_login(active, magnolia)
    values = dict(magnolia, **{"iptv_simple.enabled": "true"})
    if same:
        local_settings = settings_at(local / "settings.xml")
        keep = ["epg_url", "hidden_channel_groups"]
        keep.extend(field + slot for slot in ("1", "2") for field in PROFILE_FIELDS)
        values.update({field: local_settings[field] for field in keep if local_settings.get(field)})
    clear = {"hidden_channel_groups", "epg_url"}
    clear.update(field + slot for slot in ("1", "2") for field in PROFILE_FIELDS)
    _apply_settings(target / "settings.xml", values, clear)
    hidden_groups = target / "hidden_groups.json"
    if same and (local / "hidden_groups.json").is_file():
        shutil.copyfile(local / "hidden_groups.json", hidden_groups)
    else:
        hidden_groups.unlink(missing_ok=True)

    # Packaged exports may correspond to a different account. The existing
    # GIPTV/EPG bootstrap reads these stubs and generates the correct local files.
    exports = target / "iptv_simple"
    exports.mkdir(parents=True, exist_ok=True)
    source = local / "iptv_simple"
    if same and current_guide(source / "playlist.m3u8", source / "epg.xml"):
        for filename in PVR_EXPORT_FILES:
            if (source / filename).is_file():
                shutil.copyfile(source / filename, exports / filename)
    else:
        (exports / "playlist.m3u8").write_bytes(b"#EXTM3U\n")
        (exports / "epg.xml").write_bytes(b"<tv />\n")
        (exports / "sync_state.json").unlink(missing_ok=True)


def _apply_native_all_debrid(path, active, key, username, enabled):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        if active.is_file():
            with closing(sqlite3.connect(active.resolve().as_uri() + "?mode=ro", uri=True)) as source:
                with closing(sqlite3.connect(path)) as staged:
                    source.backup(staged)
    with closing(sqlite3.connect(path, timeout=10)) as connection:
        connection.execute("PRAGMA journal_mode=DELETE").fetchone()
        connection.execute("PRAGMA secure_delete=ON")
        connection.execute(
            "CREATE TABLE IF NOT EXISTS settings "
            "(setting_id text not null unique, setting_type text, setting_default text, setting_value text)"
        )
        _write_native_all_debrid(connection, key, username, enabled)
        connection.commit()
        connection.execute("VACUUM")


def _native_all_debrid_settings(key, username, enabled):
    return (
        ("ad.token", "string", "empty_setting", key if enabled else "empty_setting"),
        ("ad.account_id", "string", "empty_setting", username if enabled else "empty_setting"),
        ("ad.enabled", "boolean", "false", "true" if enabled else "false"),
    )


def _write_native_all_debrid(connection, key, username, enabled):
    connection.executemany(
        "INSERT INTO settings(setting_id, setting_type, setting_default, setting_value) VALUES (?, ?, ?, ?) "
        "ON CONFLICT(setting_id) DO UPDATE SET setting_value=excluded.setting_value",
        _native_all_debrid_settings(key, username, enabled),
    )


def _sync_live_native_all_debrid(addon, cache_prefix, key, username, enabled):
    profile = Path(xbmcvfs.translatePath(addon.getAddonInfo("profile")))
    database = profile / "databases" / "settings.db"
    if not database.is_file():
        return False
    with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=rw", uri=True, timeout=0.75)) as connection:
        with connection:
            _write_native_all_debrid(connection, key, username, enabled)
    # The add-ons read these native caches before consulting SQLite. Invalidate
    # only the three changed fields after the database commit succeeds.
    window = xbmcgui.Window(10000)
    for field, _, _, _ in _native_all_debrid_settings(key, username, enabled):
        window.clearProperty(f"{cache_prefix}.{field}")
    return True


def _all_debrid_settings(key, username, disabled):
    standard = {"alldebrid.token": key, "alldebrid.username": username}
    alternate = {**standard, "alldebridtoken": key, "alldebridusername": username, "alldebrid.enable": "true"}
    settings = {
        ACCOUNT_MANAGER: {**standard, "alldebrid.apikey": key},
        "script.module.myaccounts": standard,
        COSMOS: {"ad_api_key": key, "ad_auth_done": "true", "ad_enabled": "true"},
        "plugin.video.genocide": alternate,
        "plugin.video.otaku": {**standard, "alldebrid.enabled": "true"},
        "plugin.video.prism": {"alldebrid.apikey": key, "alldebrid.username": username, "alldebrid.enabled": "true"},
        "plugin.video.thechains": {**standard, "debrid_use_ad": "true"},
        "plugin.video.zoro": alternate,
        RESOLVEURL: {"AllDebridResolver_token": key, "AllDebridResolver_enabled": "true"},
    }
    for addon_id in disabled.intersection(settings):
        settings[addon_id] = {
            field: "false" if field in ALLDEBRID_BOOLEAN_FIELDS else ""
            for field in settings[addon_id]
        }
    if disabled.intersection(ACCOUNT_MANAGER_AD_TARGETS):
        # Account Manager's unattended startup sync ignores the Wizard's choices.
        settings[ACCOUNT_MANAGER]["sync.ad.service"] = "false"
    return settings


def _gears_has_shared_account(addon):
    resolver = Path(xbmcvfs.translatePath(addon.getAddonInfo("path"))) / "resources" / "lib" / "modules" / "resolver_accounts.py"
    if not resolver.is_file():
        return False
    try:
        shared = xbmcaddon.Addon(RESOLVEURL)
        if shared.getSetting("AllDebridResolver_token") and shared.getSetting("AllDebridResolver_enabled") != "false":
            return True
    except RuntimeError:
        pass
    try:
        xbmcaddon.Addon("script.module.starfleetresolve")
    except RuntimeError:
        return False
    return True


def sync_installed_all_debrid(account, disabled=frozenset()):
    """Update only declared AllDebrid settings in supported installed add-ons."""
    disabled = frozenset(disabled)
    synced = deferred = 0
    for addon_id, values in _all_debrid_settings(account["key"], account["username"], disabled).items():
        try:
            addon = xbmcaddon.Addon(addon_id)
        except RuntimeError:
            continue
        try:
            root = Path(xbmcvfs.translatePath(addon.getAddonInfo("path")))
            settings = ElementTree.parse(root / "resources" / "settings.xml")
            declared = {node.get("id") for node in settings.iter("setting")}
            updates = {key: value for key, value in values.items() if key in declared}
            if not updates:
                deferred += 1
                continue
            for key, value in updates.items():
                addon.setSetting(key, value)
            if all(addon.getSetting(key) == value for key, value in updates.items()):
                if addon_id == COSMOS and addon_id in disabled:
                    profile = Path(xbmcvfs.translatePath(addon.getAddonInfo("profile")))
                    (profile / "ad_token.json").unlink(missing_ok=True)
                synced += 1
            else:
                deferred += 1
        except (OSError, RuntimeError, ValueError, ElementTree.ParseError):
            deferred += 1
    for addon_id, cache_prefix in NATIVE_DEBRID_ADDONS.items():
        try:
            addon = xbmcaddon.Addon(addon_id)
        except RuntimeError:
            continue
        try:
            enabled = addon_id not in disabled
            applied = _sync_live_native_all_debrid(addon, cache_prefix, account["key"], account["username"], enabled)
            if applied and (enabled or addon_id != GEARS or not _gears_has_shared_account(addon)):
                synced += 1
            else:
                deferred += 1
        except (OSError, RuntimeError, ValueError, sqlite3.Error):
            deferred += 1
    return synced, deferred


def apply(staged_userdata, data_root, profile_addons, alldebrid, magnolia, current_guide, disabled=frozenset()):
    target = Path(staged_userdata) / "addon_data"
    local = Path(data_root)
    key, username = alldebrid["key"], alldebrid["username"]
    disabled = frozenset(disabled)
    for addon_id, values in _all_debrid_settings(key, username, disabled).items():
        if addon_id in profile_addons:
            _apply_settings(target / addon_id / "settings.xml", values)
    for addon_id in NATIVE_DEBRID_ADDONS:
        if addon_id in profile_addons:
            relative = Path(addon_id) / "databases" / "settings.db"
            _apply_native_all_debrid(target / relative, local / relative, key, username, addon_id not in disabled)
    if COSMOS in profile_addons:
        path = target / COSMOS / "ad_token.json"
        if COSMOS in disabled:
            path.unlink(missing_ok=True)
        else:
            path.write_text(json.dumps({"api_key": key, "created_at": int(time.time())}), encoding="utf-8")
    if GIPTV in profile_addons:
        _apply_magnolia(target, local, magnolia, current_guide)
