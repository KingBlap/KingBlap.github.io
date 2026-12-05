"""Apply verified accounts to the Wizard's existing transactional install stage."""

from contextlib import closing
import json
import shutil
import sqlite3
import time
from pathlib import Path
from xml.etree import ElementTree

from .account_gate import MAGNOLIA_FIELDS, settings_at
from .giptv_login import _provider_address


GIPTV = "plugin.video.giptv"
PVR_EXPORT_FILES = ("playlist.m3u8", "epg.xml", "sync_state.json")
PROFILE_FIELDS = (*MAGNOLIA_FIELDS, "epg_url")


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


def _apply_native_all_debrid(path, active, key, username):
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
        connection.executemany(
            "INSERT INTO settings(setting_id, setting_type, setting_default, setting_value) VALUES (?, ?, ?, ?) "
            "ON CONFLICT(setting_id) DO UPDATE SET setting_value=excluded.setting_value",
            (
                ("ad.token", "string", "empty_setting", key),
                ("ad.account_id", "string", "empty_setting", username),
                ("ad.enabled", "boolean", "false", "true"),
            ),
        )
        connection.commit()
        connection.execute("VACUUM")


def apply(staged_userdata, data_root, profile_addons, alldebrid, magnolia, current_guide):
    target = Path(staged_userdata) / "addon_data"
    local = Path(data_root)
    key, username = alldebrid["key"], alldebrid["username"]
    standard = {"alldebrid.token": key, "alldebrid.username": username}
    alternate = {**standard, "alldebridtoken": key, "alldebridusername": username, "alldebrid.enable": "true"}
    settings_by_addon = {
        "script.module.acctmgr": {**standard, "alldebrid.apikey": key},
        "script.module.myaccounts": standard,
        "plugin.video.cosmos": {"ad_api_key": key, "ad_auth_done": "true", "ad_enabled": "true"},
        "plugin.video.genocide": alternate,
        "plugin.video.otaku": {**standard, "alldebrid.enabled": "true"},
        "plugin.video.prism": {"alldebrid.apikey": key, "alldebrid.username": username, "alldebrid.enabled": "true"},
        "plugin.video.thechains": {**standard, "debrid_use": "true", "debrid_use_ad": "true"},
        "plugin.video.zoro": alternate,
        "script.module.resolveurl": {"AllDebridResolver_token": key, "AllDebridResolver_enabled": "true"},
    }
    for addon_id, values in settings_by_addon.items():
        if addon_id in profile_addons:
            _apply_settings(target / addon_id / "settings.xml", values)
    for addon_id in ("plugin.video.forge", "plugin.video.gears"):
        if addon_id in profile_addons:
            relative = Path(addon_id) / "databases" / "settings.db"
            _apply_native_all_debrid(target / relative, local / relative, key, username)
    if "plugin.video.cosmos" in profile_addons:
        path = target / "plugin.video.cosmos" / "ad_token.json"
        path.write_text(json.dumps({"api_key": key, "created_at": int(time.time())}), encoding="utf-8")
    if GIPTV in profile_addons:
        _apply_magnolia(target, local, magnolia, current_guide)
