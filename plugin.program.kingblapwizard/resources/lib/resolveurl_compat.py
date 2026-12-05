"""Support the documented AllDebrid file-list response in vetted private add-ons."""

import hashlib
import os
from pathlib import Path
import stat
import tempfile


_RESOLVEURL = "script.module.resolveurl"
_GEARS = "plugin.video.gears"
_ZORO = "plugin.video.zoro"
_GENOCIDE = "plugin.video.genocide"
_OTAKU = "plugin.video.otaku"
_SOURCES = {
    _RESOLVEURL: (
        "lib/resolveurl/plugins/alldebrid.py",
        "df6fceafc00156d046aa19b2b562a8d12997440cf5263b43738af1e6d1a11bfe",
    ),
    _GEARS: (
        "resources/lib/apis/alldebrid_api.py",
        "75d34755fdc88a0e58f37d4e7ccc9dba286d08f905acc808f8d1a27c1d235533",
    ),
    _ZORO: (
        "resources/lib/debrid/alldebrid.py",
        "b09b9703e7e09d125b36f9f474343c5840b9583d0e6f85fe5513f217172412c5",
    ),
    _GENOCIDE: (
        "resources/lib/debrid/alldebrid.py",
        "1cceeefc0df0acb878d29c8fe2b5f0d5765f7f41e342ac864ce6354a7eb59abb",
    ),
    _OTAKU: (
        "resources/lib/debrid/all_debrid.py",
        "8d8fa4f77ce4af5a8b92f9a28a43e87fdbc3e53e7b1d928e5323a560fed286ce",
    ),
}
PLAYBACK_ADDON_IDS = tuple(_SOURCES)
_MARKER = "# KingBlap: read missing AllDebrid files only after a transfer is ready."

_READY = '''
def _kingblap_ad_ready(transfer, transfer_id):
    transfer_id = str(transfer_id)
    return (
        isinstance(transfer, dict)
        and transfer.get("statusCode") in (4, "4")
        and transfer_id.isascii()
        and transfer_id.isdecimal()
        and int(transfer_id) > 0
        and str(transfer.get("id", transfer_id)) == transfer_id
    )
'''
_MATCHING = '''
def _kingblap_ad_matching_magnet(records, transfer_id):
    if isinstance(records, dict):
        records = [records]
    if not isinstance(records, list):
        return {}
    return next(
        (record for record in records
         if isinstance(record, dict) and str(record.get("id")) == str(transfer_id)),
        {},
    )
'''
_FILES_RESPONSE = '''
def _kingblap_ad_listed_files(response, transfer_id):
    if not isinstance(response, dict) or response.get("status") not in (None, "success"):
        return []
    data = response.get("data", response)
    if not isinstance(data, dict):
        return []
    return _kingblap_ad_matching_magnet(data.get("magnets"), transfer_id).get("files")
'''
_STATUS_RECORD = '''
def _kingblap_ad_status_record(status, transfer_id):
    if not isinstance(status, dict):
        return {}
    records = status.get("magnets")
    if isinstance(records, dict) and "id" not in records:
        return records
    return _kingblap_ad_matching_magnet(records, transfer_id)
'''
_LEAF_FILES = '''
def _kingblap_ad_leaf_files(tree):
    if not isinstance(tree, list):
        return []
    files = []
    stack = list(reversed(tree))
    while stack:
        node = stack.pop()
        if not isinstance(node, dict):
            continue
        children = node.get("e")
        if isinstance(children, list):
            stack.extend(reversed(children))
        elif isinstance(node.get("n"), str) and node["n"] and isinstance(node.get("l"), str) and node["l"]:
            size = node.get("s")
            files.append(dict(node, s=size if isinstance(size, (int, float)) else 0))
    return files
'''

_RESOLVEURL_ANCHOR = "                    transfer_info = self.__list_transfer(transfer_id)\n                    if return_all:\n"
_RESOLVEURL_REPLACEMENT = '''                    transfer_info = self.__list_transfer(transfer_id)
                    files = transfer_info.get("files") if isinstance(transfer_info, dict) else None
                    if files is None or files == []:
                        if not _kingblap_ad_ready(transfer_info, transfer_id):
                            raise ResolverError("AllDebrid: The selected transfer is not ready.")
                        try:
                            response = json.loads(self.net.http_POST(
                                api_url + "/magnet/files",
                                form_data={"id[]": transfer_id},
                                headers=self.headers,
                            ).content)
                        except Exception:
                            raise ResolverError("AllDebrid: Could not list files for the selected transfer.") from None
                        files = _kingblap_ad_listed_files(response, transfer_id)
                    files = [
                        entry for entry in _kingblap_ad_leaf_files(files)
                        if any(entry["n"].lower().endswith(ext) for ext in FORMATS)
                    ]
                    if not files:
                        raise ResolverError("AllDebrid: The selected transfer has no playable files.")
                    transfer_info = dict(transfer_info, files=files)
                    if return_all:
'''

_GEARS_ANCHOR = '''\tdef browse_folder(self, folder_id):
\t\ttry: links = self.correct_files_list(self.list_transfer(folder_id).get('files', []))
\t\texcept: links = []
\t\treturn links
'''
_GEARS_REPLACEMENT = '''\tdef browse_folder(self, folder_id):
\t\ttry:
\t\t\ttransfer = self.list_transfer(folder_id)
\t\t\tif isinstance(transfer, list):
\t\t\t\ttransfer = _kingblap_ad_matching_magnet(transfer, folder_id)
\t\t\tfiles = transfer.get('files') if isinstance(transfer, dict) else None
\t\t\tif files is None or files == []:
\t\t\t\tif not _kingblap_ad_ready(transfer, folder_id):
\t\t\t\t\treturn []
\t\t\t\tresponse = self._post('magnet/files', {'id[]': [folder_id]})
\t\t\t\tfiles = _kingblap_ad_leaf_files(_kingblap_ad_listed_files(response, folder_id))
\t\t\treturn self.correct_files_list(list(files)) if isinstance(files, list) else []
\t\texcept Exception:
\t\t\treturn []
'''

_NATIVE_PLAYBACK_ANCHOR = (
    "\t\t\textras_filtering_list = extras_filter()\n"
    "\t\t\ttransfer_id = self.create_transfer(magnet_url)\n"
    "\t\t\ttransfer_info = self.list_transfer(transfer_id)\n"
    "\t\t\tif not transfer_info:"
)
_NATIVE_PLAYBACK_REPLACEMENT = '''\t\t\textras_filtering_list = extras_filter()
\t\t\ttransfer_id = self.create_transfer(magnet_url)
\t\t\ttransfer_info = self.list_transfer(transfer_id)
\t\t\tif isinstance(transfer_info, list):
\t\t\t\ttransfer_info = _kingblap_ad_matching_magnet(transfer_info, transfer_id)
\t\t\tif _kingblap_ad_ready(transfer_info, transfer_id):
\t\t\t\tfiles = transfer_info.get('files')
\t\t\t\tif files is None or files == []:
\t\t\t\t\tfiles = _kingblap_ad_leaf_files(self._get_magnet_files(transfer_id))
\t\t\t\t\ttransfer_info = dict(transfer_info, files=files)
\t\t\tif not transfer_info:'''

_OTAKU_SELECTED_ANCHOR = '''        if not status_data or 'magnets' not in status_data or 'files' not in status_data['magnets']:
            self.delete_magnet(magnet_id)
            return None
        details = status_data['magnets']['files']
'''
_OTAKU_SELECTED_REPLACEMENT = '''        details = self._kingblap_selected_transfer_files(status_data, magnet_id)
        if not details:
            transfer = _kingblap_ad_status_record(status_data, magnet_id)
            if self.autodelete or not _kingblap_ad_ready(transfer, magnet_id):
                self.delete_magnet(magnet_id)
            return None
'''
_OTAKU_FOREGROUND_ANCHOR = "            details = magnet_status['magnets']['files']\n"
_OTAKU_FOREGROUND_REPLACEMENT = '''            details = self._kingblap_selected_transfer_files(magnet_status, magnet_id)
            if not details:
                if self.autodelete:
                    self.delete_magnet(magnet_id)
                if runinforground:
                    control.progressDialog.close()
                return None
'''
_OTAKU_METHOD_ANCHOR = "    def resolve_cloud(self, source, pack_select):\n"
_OTAKU_METHOD_REPLACEMENT = '''    def _kingblap_selected_transfer_files(self, status, magnet_id):
        transfer = _kingblap_ad_status_record(status, magnet_id)
        files = transfer.get("files")
        if files is None or files == []:
            if not self.token or not _kingblap_ad_ready(transfer, magnet_id):
                return []
            try:
                response = client.post(
                    "https://api.alldebrid.com/v4/magnet/files",
                    data={"id[]": [magnet_id]},
                    headers={"Authorization": "Bearer " + self.token},
                )
                files = _kingblap_ad_listed_files(response.json(), magnet_id) if response else []
            except Exception:
                return []
        return _kingblap_ad_leaf_files(files)

    def resolve_cloud(self, source, pack_select):
'''


def _transform(addon_id, original):
    _, expected = _SOURCES[addon_id]
    if _MARKER.encode() in original:
        return "already-supported", None
    normalized = original.replace(b"\r\n", b"\n")
    mixed_endings = b"\r\n" in original and b"\n" in original.replace(b"\r\n", b"")
    if mixed_endings or hashlib.sha256(normalized).hexdigest() != expected:
        if addon_id in (_RESOLVEURL, _GEARS) and b"magnet/files" in original:
            return "already-supported", None
        return "unsupported", None

    if addon_id == _RESOLVEURL:
        edits = [(_RESOLVEURL_ANCHOR, _RESOLVEURL_REPLACEMENT)]
    elif addon_id == _GEARS:
        edits = [(_GEARS_ANCHOR, _GEARS_REPLACEMENT)]
    elif addon_id == _OTAKU:
        edits = [
            (_OTAKU_SELECTED_ANCHOR, _OTAKU_SELECTED_REPLACEMENT),
            (_OTAKU_FOREGROUND_ANCHOR, _OTAKU_FOREGROUND_REPLACEMENT),
            (_OTAKU_METHOD_ANCHOR, _OTAKU_METHOD_REPLACEMENT),
        ]
    else:
        edits = [(_NATIVE_PLAYBACK_ANCHOR, _NATIVE_PLAYBACK_REPLACEMENT)]
    ending = "\r\n" if b"\r\n" in original else "\n"
    updated = original
    for anchor, replacement in edits:
        before = anchor.replace("\n", ending).encode()
        after = replacement.replace("\n", ending).encode()
        if updated.count(before) != 1:
            return "unsupported", None
        updated = updated.replace(before, after, 1)
    helpers = [_READY, _MATCHING, _LEAF_FILES]
    if addon_id in (_RESOLVEURL, _GEARS, _OTAKU):
        helpers.append(_FILES_RESPONSE)
    if addon_id == _OTAKU:
        helpers.append(_STATUS_RECORD)
    helpers = (_MARKER + "\n".join(helpers)).replace("\n", ending).encode()
    updated = updated.rstrip(b"\r\n") + ending.encode() * 2 + helpers
    compile(updated, _SOURCES[addon_id][0], "exec")
    return "patched", updated


def patch_addon(addon_root):
    """Apply a byte-gated atomic source edit to a staged or installed add-on."""
    addon_root = Path(addon_root)
    addon_id = addon_root.name
    if addon_id not in _SOURCES:
        return "unsupported"
    path = addon_root / _SOURCES[addon_id][0]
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
