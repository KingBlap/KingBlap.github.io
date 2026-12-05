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


def _transform(addon_id, original):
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


def patch_addon(addon_root):
    """Apply the selected-transfer fix to a staged or installed Zoro or Genocide add-on."""
    addon_root = Path(addon_root)
    addon_id = addon_root.name
    if addon_id not in _SOURCES:
        return "unsupported"
    path = addon_root / _SOURCE_PATH
    if not path.is_file():
        return "missing"
    if path.is_symlink():
        return "unsupported"
    try:
        path.resolve().relative_to(addon_root.resolve())
    except ValueError:
        return "unsupported"
    original = path.read_bytes()
    status, updated = _transform(addon_id, original)
    if updated is None:
        return status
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
            return "unsupported"
        os.replace(pending_path, path)
    finally:
        if pending_path is not None:
            pending_path.unlink(missing_ok=True)
    return "patched"
