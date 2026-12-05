"""Repair selected AllDebrid magnet playback in vetted Zoro and Genocide builds."""

import hashlib
import os
from pathlib import Path
import stat
import tempfile


_SOURCES = {
    "plugin.video.zoro": (
        "b09b9703e7e09d125b36f9f474343c5840b9583d0e6f85fe5513f217172412c5",
        "5043ef609d86dbe5f568b272dc3c1b080c017c8b2a0541166737b69ce57d187a",
    ),
    "plugin.video.genocide": (
        "1cceeefc0df0acb878d29c8fe2b5f0d5765f7f41e342ac864ce6354a7eb59abb",
        "27faf289403f565e2408e1602628c01fb9466989b7b0dd9fa55d03f8f5c7bc10",
    ),
}
_SOURCE_PATH = "resources/lib/debrid/alldebrid.py"
PLAYBACK_ADDON_IDS = tuple(_SOURCES)
_MARKER = "# KingBlap: keep the selected transfer alive through link unlock."
_HELPER = '''

def _kingblap_ad_valid_transfer_id(value):
    value = str(value)
    return value.isascii() and value.isdecimal() and bool(value.lstrip("0"))
'''

_NATIVE_EDITS = (
    (
        "\tdef create_transfer(self, magnet):\n"
        "\t\ttry:\n"
        "\t\t\turl = 'magnet/upload'\n",
        "\tdef create_transfer(self, magnet, selected=False):\n"
        "\t\ttry:\n"
        "\t\t\turl = 'magnet/upload'\n",
    ),
    (
        "\t\t\tresult = self._get(url, url_append)\n"
        "\t\t\ttry: result = result['magnets'][0]\n",
        "\t\t\tif selected:\n"
        "\t\t\t\tresult = self._post(url, {'magnets[]': [magnet]})\n"
        "\t\t\telse:\n"
        "\t\t\t\tresult = self._get(url, url_append)\n"
        "\t\t\ttry: result = result['magnets'][0]\n",
    ),
    (
        "\t\t\ttransfer_id = self.create_transfer(magnet_url)\n"
        "\t\t\ttransfer_info = self.list_transfer(transfer_id)\n"
        "\t\t\tif isinstance(transfer_info, list):\n",
        "\t\t\ttransfer_id = self.create_transfer(magnet_url, selected=True)\n"
        "\t\t\tif not _kingblap_ad_valid_transfer_id(transfer_id): return None\n"
        "\t\t\ttransfer_info = self.list_transfer(transfer_id)\n"
        "\t\t\tif isinstance(transfer_info, list):\n",
    ),
    (
        "\t\t\tif not self.store_to_cloud: self.delete_transfer(transfer_id)\n"
        "\t\t\tif not media_id:\n",
        "\t\t\tif not media_id:\n"
    ),
    (
        "\t\t\tfile_url = self.unrestrict_link(media_id)\n"
        "\t\t\tif not file_url:\n",
        "\t\t\tfile_url = self.unrestrict_link(media_id)\n"
        "\t\t\tif file_url and not self.store_to_cloud: self.delete_transfer(transfer_id)\n"
        "\t\t\tif not file_url:\n",
    ),
    (
        "\t\t\tif transfer_id: self.delete_transfer(transfer_id)\n"
        "\t\t\treturn None\n\n"
        "\tdef display_magnet_pack",
        "\t\t\treturn None\n\n"
        "\tdef display_magnet_pack",
    ),
)


def _transform_transfer(addon_id, original):
    fresh_sha, files_compat_sha = _SOURCES[addon_id]
    normalized = original.replace(b"\r\n", b"\n")
    if b"\r\n" in original and b"\n" in original.replace(b"\r\n", b""):
        return "unsupported", None
    ending = b"\r\n" if b"\r\n" in original else b"\n"
    source_sha = hashlib.sha256(normalized).hexdigest()
    if source_sha == fresh_sha:
        from . import resolveurl_compat

        result, normalized = resolveurl_compat._transform(addon_id, normalized)
        if result != "patched" or hashlib.sha256(normalized).hexdigest() != files_compat_sha:
            return "unsupported", None
    elif source_sha != files_compat_sha:
        if _MARKER.encode() in normalized:
            return "already-supported", None
        return "unsupported", None

    updated = normalized.decode("utf-8")
    for before, after in _NATIVE_EDITS:
        if updated.count(before) != 1:
            return "unsupported", None
        updated = updated.replace(before, after, 1)
    updated = (updated.rstrip("\n") + "\n\n" + _MARKER + _HELPER).encode().replace(b"\n", ending)
    compile(updated, _SOURCE_PATH, "exec")
    return "patched", updated

_SOURCES_PATH = "resources/lib/modules/sources.py"
_MANUAL_INPUTS = {
    "plugin.video.zoro": (
        "eab33ce1da3684e4c255d57ec8053bdc9718184cfc5bbd1415a2de2e785232ad",
        "0287eba54a11acf6379f6ea5a6bdcad837ee4225c57ec61390ccf41bcf3de3b0",
    ),
    "plugin.video.genocide": (
        "a7220df41e8ba9bae50fa2db4bd038c60cd0802ddf2c6cc0e2533d7ac236e2a7",
        "3214eef61cd1a6a3cad96a1bccbbe000d01aadb96925b07c0682ed093e97a86c",
    ),
}
_MANUAL_OUTPUTS = {
    "plugin.video.zoro": (
        "4d9f4540ec0ca1bd93de36e91a5563d9e96fd3c12690e9b94959bac2120d8774",
        "d0593ccad27111a4c4274416d4a0bd5c2de8e579a5966096a8ac579ab3c07866",
    ),
    "plugin.video.genocide": (
        "f37ebaa56866965e0104008424b53058609ee6d5f37532498ea915bc28f3476f",
        "eba912f8711368c50503ae4aab0af5178c18a617f6b7bc798ced3ea9d95fb8e1",
    ),
}
_MANUAL_MARKER = "# KingBlap: allow one manual AllDebrid selection to become ready."
_PROVIDER_EDITS = (
    (
        "\t\t\turl = 'link/unlock'\n"
        "\t\t\turl_append = '&link=%s' % link\n"
        "\t\t\tresponse = self._get(url, url_append)\n",
        "\t\t\tresponse = self._post('link/unlock', {'link': link})\n"
        "\t\t\tif not isinstance(response, dict): return None\n",
    ),
    (
        "\tdef resolve_magnet(self, magnet_url, info_hash, season, episode, ep_title):\n",
        "\tdef resolve_magnet(self, magnet_url, info_hash, season, episode, ep_title, manual_stop=None, manual_state=None):\n",
    ),
    (
        "\t\t\ttransfer_id = self.create_transfer(magnet_url, selected=True)\n"
        "\t\t\tif not _kingblap_ad_valid_transfer_id(transfer_id): return None\n"
        "\t\t\ttransfer_info = self.list_transfer(transfer_id)\n"
        "\t\t\tif isinstance(transfer_info, list):\n"
        "\t\t\t\ttransfer_info = _kingblap_ad_matching_magnet(transfer_info, transfer_id)\n",
        "\t\t\tif _kingblap_ad_stopped(manual_stop): return None\n"
        "\t\t\ttransfer_id = self.create_transfer(magnet_url, selected=True)\n"
        "\t\t\tif not _kingblap_ad_valid_transfer_id(transfer_id) or _kingblap_ad_stopped(manual_stop): return None\n"
        "\t\t\tif manual_stop is not None:\n"
        "\t\t\t\ttransfer_info = _kingblap_ad_wait_ready(self.list_transfer, transfer_id, manual_stop, manual_state)\n"
        "\t\t\t\tif transfer_info is None: return None\n"
        "\t\t\telse:\n"
        "\t\t\t\ttransfer_info = self.list_transfer(transfer_id)\n"
        "\t\t\t\tif isinstance(transfer_info, list):\n"
        "\t\t\t\t\ttransfer_info = _kingblap_ad_matching_magnet(transfer_info, transfer_id)\n",
    ),
    (
        "\t\t\tif not transfer_info: return log_utils.log('AllDebrid: Error RESOLVE MAGNET",
        "\t\t\tif _kingblap_ad_stopped(manual_stop): return None\n"
        "\t\t\tif not transfer_info: return log_utils.log('AllDebrid: Error RESOLVE MAGNET",
    ),
    (
        "\t\t\t\t\ttry:\n"
        "\t\t\t\t\t\tlink_info = cache.get(self.unrestrict_link, 168, link, True)  # returnAll=True path\n",
        "\t\t\t\t\tif _kingblap_ad_stopped(manual_stop): return None\n"
        "\t\t\t\t\ttry:\n"
        "\t\t\t\t\t\tlink_info = cache.get(self.unrestrict_link, 168, link, True)  # returnAll=True path\n",
    ),
    (
        "\t\t\tfile_url = self.unrestrict_link(media_id)\n"
        "\t\t\tif file_url and not self.store_to_cloud: self.delete_transfer(transfer_id)\n",
        "\t\t\tif _kingblap_ad_stopped(manual_stop): return None\n"
        "\t\t\tfile_url = self.unrestrict_link(media_id)\n"
        "\t\t\tif _kingblap_ad_stopped(manual_stop): return None\n"
        "\t\t\tif file_url and not self.store_to_cloud: self.delete_transfer(transfer_id)\n",
    ),
)
_PROVIDER_HELPERS = '''

def _kingblap_ad_stopped(stop):
    return stop is not None and (stop.is_set() or control.monitor.abortRequested())


def _kingblap_ad_wait_ready(list_transfer, transfer_id, stop, state):
    for attempt in range(3):
        if _kingblap_ad_stopped(stop):
            return None
        record = _kingblap_ad_matching_magnet(list_transfer(transfer_id), transfer_id)
        if _kingblap_ad_stopped(stop):
            return None
        if str(record.get("statusCode")) not in ("0", "1", "2", "3"):
            return record if _kingblap_ad_ready(record, transfer_id) else None
        if attempt == 2:
            if state is not None:
                state["pending"] = True
            return None
        if stop.wait(1):
            return None
'''

_DISPATCH_EDITS = (
    ("from threading import Thread\n", "from threading import Event, Thread\n"),
    ("from urllib.parse import unquote\n", "from urllib.parse import unquote, urlsplit\n"),
    (
        "\tdef playItem(self, title, items, chosen_source, meta):\n"
        "\t\ttry:\n",
        "\tdef playItem(self, title, items, chosen_source, meta):\n"
        "\t\tmanual_stop, manual_state = None, {}\n"
        "\t\ttry:\n",
    ),
    (
        "\t\t\t\tchosen_source = jsloads(chosen_source)\n"
        "\t\t\t\tsource_index = items.index(chosen_source[0])\n",
        "\t\t\t\tchosen_source = jsloads(chosen_source)\n"
        "\t\t\t\tif not chosen_source:\n"
        "\t\t\t\t\tself.url = None\n"
        "\t\t\t\t\treturn self.errorForSources()\n"
        "\t\t\t\tif _kingblap_is_ad_magnet(chosen_source[0]):\n"
        "\t\t\t\t\tmanual_stop = Event()\n"
        "\t\t\t\t\tresolve_items = chosen_source[:1]\n"
        "\t\t\t\telse:\n"
        "\t\t\t\t\tsource_index = items.index(chosen_source[0])\n",
    ),
    (
        "\t\t\t\tsource_len = len(items)\n"
        "\t\t\t\tnext_end = min(source_len, source_index+41)\n"
        "\t\t\t\tsources_next = items[source_index+1:next_end]\n"
        "\t\t\t\tsources_prev = [] if next_end < source_len else items[0:41-(source_len-source_index)]\n"
        "\t\t\t\tresolve_items = [i for i in chosen_source + sources_next + sources_prev]\n",
        "\t\t\t\t\tsource_len = len(items)\n"
        "\t\t\t\t\tnext_end = min(source_len, source_index+41)\n"
        "\t\t\t\t\tsources_next = items[source_index+1:next_end]\n"
        "\t\t\t\t\tsources_prev = [] if next_end < source_len else items[0:41-(source_len-source_index)]\n"
        "\t\t\t\t\tresolve_items = [i for i in chosen_source + sources_next + sources_prev]\n",
    ),
    (
        "\t\t\t\t\tresolve_index = items.index(resolve_items[i])+1\n",
        "\t\t\t\t\tresolve_index = 1 if manual_stop is not None and resolve_items[i] not in items else items.index(resolve_items[i])+1\n",
    ),
    (
        "\t\t\t\t\tw = Thread(target=self.sourcesResolve, args=(resolve_items[i],))\n"
        "\t\t\t\t\tw.start()\n"
        "\t\t\t\t\tfor x in range(50):\n"
        "\t\t\t\t\t\ttry:\n"
        "\t\t\t\t\t\t\tif control.monitor.abortRequested(): return sysexit()\n"
        "\t\t\t\t\t\t\tif self.progressDialog == control.progressDialogBG and self.progressDialog.iscanceled():\n"
        "\t\t\t\t\t\t\t\tcontrol.notification(message=32398)\n"
        "\t\t\t\t\t\t\t\tcontrol.cancelPlayback()\n"
        "\t\t\t\t\t\t\t\tself.progressDialog.close()\n"
        "\t\t\t\t\t\t\t\tdel self.progressDialog\n"
        "\t\t\t\t\t\t\t\treturn\n"
        "\t\t\t\t\t\texcept: pass\n"
        "\t\t\t\t\t\tif not w.is_alive(): break\n"
        "\t\t\t\t\t\tcontrol.sleep(300)\n",
        "\t\t\t\t\targs = (resolve_items[i],)\n"
        "\t\t\t\t\tif manual_stop is not None:\n"
        "\t\t\t\t\t\tself.url = None\n"
        "\t\t\t\t\t\targs += (manual_stop, manual_state)\n"
        "\t\t\t\t\tw = Thread(target=self.sourcesResolve, args=args)\n"
        "\t\t\t\t\tw.start()\n"
        "\t\t\t\t\ttry:\n"
        "\t\t\t\t\t\tfor x in range(50):\n"
        "\t\t\t\t\t\t\ttry:\n"
        "\t\t\t\t\t\t\t\tif control.monitor.abortRequested(): return sysexit()\n"
        "\t\t\t\t\t\t\t\tif self.progressDialog == control.progressDialogBG and self.progressDialog.iscanceled():\n"
        "\t\t\t\t\t\t\t\t\tcontrol.notification(message=32398)\n"
        "\t\t\t\t\t\t\t\t\tcontrol.cancelPlayback()\n"
        "\t\t\t\t\t\t\t\t\tself.progressDialog.close()\n"
        "\t\t\t\t\t\t\t\t\tdel self.progressDialog\n"
        "\t\t\t\t\t\t\t\t\treturn\n"
        "\t\t\t\t\t\t\texcept: pass\n"
        "\t\t\t\t\t\t\tif not w.is_alive(): break\n"
        "\t\t\t\t\t\t\tcontrol.sleep(300)\n"
        "\t\t\t\t\tfinally:\n"
        "\t\t\t\t\t\tif manual_stop is not None:\n"
        "\t\t\t\t\t\t\tif w.is_alive(): manual_stop.set()\n"
        "\t\t\t\t\t\t\telse: self.url = manual_state.get('url')\n",
    ),
    (
        "if not any(x in self.url.lower() for x in video_extensions) and not '/dld/' in self.url:",
        "if not _kingblap_source_url_playable(resolve_items[i], self.url):",
    ),
    (
        "\t\t\tdel self.progressDialog\n\t\t\tself.errorForSources()\n\t\texcept: log_utils.error('Error playItem:",
        "\t\t\tdel self.progressDialog\n"
        "\t\t\tif manual_state.get('pending'):\n"
        "\t\t\t\treturn self.errorForSources('AllDebrid is still downloading this source. Play it once the transfer is ready.')\n"
        "\t\t\tself.errorForSources()\n\t\texcept: log_utils.error('Error playItem:",
    ),
    (
        "\tdef sourcesResolve(self, item):\n"
        "\t\ttry:\n"
        "\t\t\turl = item['url']\n"
        "\t\t\tself.url = None\n",
        "\tdef sourcesResolve(self, item, manual_stop=None, manual_state=None):\n"
        "\t\ttry:\n"
        "\t\t\turl = item['url']\n"
        "\t\t\tif manual_stop is None: self.url = None\n",
    ),
    (
        "\t\t\t\t\turl = debrid_function().resolve_magnet(url, item['hash'], season, episode, title)\n"
        "\t\t\t\t\tself.url = url\n",
        "\t\t\t\t\tif manual_stop is not None and debrid_provider == 'AllDebrid':\n"
        "\t\t\t\t\t\turl = debrid_function().resolve_magnet(url, item['hash'], season, episode, title, manual_stop, manual_state)\n"
        "\t\t\t\t\t\tif not manual_stop.is_set(): manual_state['url'] = url\n"
        "\t\t\t\t\t\treturn\n"
        "\t\t\t\t\turl = debrid_function().resolve_magnet(url, item['hash'], season, episode, title)\n"
        "\t\t\t\t\tself.url = url\n",
    ),
    (
        "\tdef errorForSources(self):\n",
        "\tdef errorForSources(self, message=None):\n",
    ),
    (
        "\t\t\tif self.url == 'close://': control.notification(message=32400)\n",
        "\t\t\tif message: control.notification(message=message)\n"
        "\t\t\telif self.url == 'close://': control.notification(message=32400)\n",
    ),
)
_DISPATCH_HELPERS = '''

def _kingblap_is_ad_magnet(item):
    return item.get("debrid") == "AllDebrid" and str(item.get("url", "")).lower().startswith("magnet:")


def _kingblap_source_url_playable(item, url):
    if not _kingblap_is_ad_magnet(item):
        return bool(url) and (any(extension in url.lower() for extension in video_extensions) or "/dld/" in url)
    if not isinstance(url, str) or any(
        char.isspace() or ord(char) < 32 or 127 <= ord(char) <= 159 or char in '|\\\\<>"'
        for char in url
    ):
        return False
    try:
        parsed = urlsplit(url)
        return (
            parsed.scheme in ("http", "https") and bool(parsed.hostname)
            and parsed.username is None and parsed.password is None
            and (parsed.port is None or parsed.port > 0)
        )
    except ValueError:
        return False
'''


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _consistent_eol(data):
    return not (b"\r\n" in data and b"\n" in data.replace(b"\r\n", b""))


def _rewrite(normalized, original, edits, helpers, relative):
    text = normalized.decode("utf-8")
    for before, after in edits:
        if text.count(before) != 1:
            return None
        text = text.replace(before, after, 1)
    newline = b"\r\n" if b"\r\n" in original else b"\n"
    updated = (text.rstrip("\n") + "\n\n" + _MANUAL_MARKER + helpers).encode().replace(b"\n", newline)
    compile(updated, relative, "exec")
    return updated


def _updated_files(addon_id, provider, dispatch):
    if not all(_consistent_eol(data) for data in (provider, dispatch)):
        return "unsupported", None
    provider_sha, dispatch_sha = _MANUAL_INPUTS[addon_id]
    expected_provider, expected_dispatch = _MANUAL_OUTPUTS[addon_id]
    before_provider = provider.replace(b"\r\n", b"\n")
    before_dispatch = dispatch.replace(b"\r\n", b"\n")
    if _digest(before_provider) == expected_provider:
        new_provider = provider
    else:
        if _digest(before_provider) != provider_sha:
            status, new_transfer = _transform_transfer(addon_id, before_provider)
            if status != "patched" or _digest(new_transfer) != provider_sha:
                return "unsupported", None
            before_provider = new_transfer
        new_provider = _rewrite(before_provider, provider, _PROVIDER_EDITS, _PROVIDER_HELPERS, _SOURCE_PATH)
    if _digest(before_dispatch) == expected_dispatch:
        new_dispatch = dispatch
    elif _digest(before_dispatch) == dispatch_sha:
        new_dispatch = _rewrite(before_dispatch, dispatch, _DISPATCH_EDITS, _DISPATCH_HELPERS, _SOURCES_PATH)
    else:
        return "unsupported", None
    if new_provider is None or new_dispatch is None:
        return "unsupported", None
    if (new_provider, new_dispatch) == (provider, dispatch):
        return "already-supported", None
    return "patched", (new_provider, new_dispatch)


def _replace(path, original, updated):
    pending_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb", dir=path.parent, prefix="." + path.name + ".", suffix=".tmp", delete=False,
        ) as pending:
            pending_path = Path(pending.name)
            pending.write(updated)
            pending.flush()
            os.fsync(pending.fileno())
        os.chmod(pending_path, stat.S_IMODE(path.stat().st_mode))
        if path.read_bytes() != original:
            return False
        os.replace(pending_path, path)
    finally:
        if pending_path is not None:
            pending_path.unlink(missing_ok=True)
    return True


def patch_addon(addon_root):
    """Apply the selected-source fix to a vetted staged or installed add-on."""
    addon_root = Path(addon_root)
    addon_id = addon_root.name
    if addon_id not in _SOURCES:
        return "unsupported"
    paths = [addon_root / relative for relative in (_SOURCE_PATH, _SOURCES_PATH)]
    for path in paths:
        if not path.is_file():
            return "missing"
        if path.is_symlink():
            return "unsupported"
        try:
            path.resolve().relative_to(addon_root.resolve())
        except ValueError:
            return "unsupported"
    original = tuple(path.read_bytes() for path in paths)
    status, updated = _updated_files(addon_id, *original)
    if updated is None:
        return status
    if any(path.read_bytes() != stored for path, stored in zip(paths, original)):
        return "unsupported"
    # The provider accepts both dispatch signatures. A retry can finish an interrupted edit.
    for path, stored, revised in zip(paths, original, updated):
        if stored != revised and not _replace(path, stored, revised):
            return "unsupported"
    return "patched"
