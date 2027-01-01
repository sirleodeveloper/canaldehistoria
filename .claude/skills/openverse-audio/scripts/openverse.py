#!/usr/bin/env python3
"""Search and download openly licensed audio through the Openverse API.

Exit codes: 0 = done, 1 = credits found files that need attention, 2 = failed.
"""
import argparse
import datetime as dt
import hashlib
import http.client
import ipaddress
import json
import os
import re
import socket
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.openverse.org/v1/audio/"
AGENT = "openverse-audio-skill/0.1"
MAX_BYTES = 100 * 1024 * 1024
MAX_JSON = 5 * 1024 * 1024
TIMEOUT = 30
SUFFIX = ".licence.json"
UUID = re.compile(r"[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}\Z")
AUDIO_EXTENSIONS = {".mp3", ".wav", ".ogg", ".oga", ".opus", ".flac", ".aif", ".aiff",
                    ".m4a", ".aac", ".mid", ".midi", ".webm", ".wma"}
RESERVED = {"con", "prn", "aux", "nul", *(f"com{i}" for i in range(10)),
            *(f"lpt{i}" for i in range(10))}
LICENSES = ["by", "by-sa", "by-nc", "by-nd", "by-nc-sa", "by-nc-nd", "cc0", "pdm",
            "sampling+", "nc-sampling+"]
RECORD_FIELDS = ["id", "title", "creator", "license", "license_version", "license_url",
                 "foreign_landing_url", "attribution", "source"]


class Refused(Exception):
    pass


# ---------------------------------------------------------------- network safety

def is_public(address):
    ip = ipaddress.ip_address(address.split("%")[0])
    ip = getattr(ip, "ipv4_mapped", None) or ip
    return ip.is_global and not ip.is_multicast


def check_url(url):
    """Allow only https URLs whose host resolves to public addresses."""
    try:
        parts = urllib.parse.urlsplit(url)
        host, port = parts.hostname, parts.port or 443
    except ValueError:
        raise Refused("refused: malformed URL")
    if parts.scheme != "https" or not host:
        raise Refused(f"refused: not an https URL: {clean(url)}")
    if parts.username is not None or parts.password is not None:
        raise Refused("refused: URL contains a user name or password")
    # Local change: behind an HTTPS proxy the proxy resolves names and applies its own
    # host allowlist, and this machine may have no DNS. Literal addresses are still checked.
    if urllib.request.getproxies().get("https") and not urllib.request.proxy_bypass(host):
        try:
            if is_public(host):
                return
            raise Refused(f"refused: {clean(host)} is a private or local address")
        except ValueError:
            if host == "localhost" or "." not in host:
                raise Refused(f"refused: {clean(host)} is a local name")
            return
    try:
        found = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except (OSError, UnicodeError) as error:
        raise Refused(f"cannot resolve {clean(host)}: {error}")
    if not found or not all(is_public(item[4][0]) for item in found):
        raise Refused(f"refused: {clean(host)} is a private or local address")


class CheckedConnection(http.client.HTTPSConnection):
    """Also check the address actually connected to (DNS can change in between)."""

    def connect(self):
        super().connect()
        if not self._tunnel_host and not is_public(self.sock.getpeername()[0]):
            self.close()
            raise Refused("refused: connected to a private or local address")


class CheckedHTTPS(urllib.request.HTTPSHandler):
    def https_open(self, request):
        return self.do_open(CheckedConnection, request)


class CheckedRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def make_opener():
    return urllib.request.build_opener(CheckedHTTPS, CheckedRedirect)


def fetch(url, opener):
    check_url(url)
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    host = urllib.parse.urlsplit(url).hostname
    try:
        return opener.open(request, timeout=TIMEOUT)
    except urllib.error.HTTPError as error:
        code, retry = error.code, error.headers.get("Retry-After")
        error.close()
        if code in (401, 403, 429):
            text = {401: "needs authentication", 403: "refused access",
                    429: "rate limit reached"}[code]
            message = f"{host} answered {code}: {text}."
            if retry:
                message += f" Retry-After: {clean(retry)}."
            raise Refused(message + " Stop here; do not try another route.")
        raise Refused(f"{host} answered HTTP {code}")
    except (urllib.error.URLError, OSError, http.client.HTTPException) as error:
        raise Refused(f"cannot reach {host}: {error}")


def get_json(url, opener):
    with fetch(url, opener) as response:
        data = response.read(MAX_JSON + 1)
    if len(data) > MAX_JSON:
        raise Refused("the API answer is too large")
    try:
        parsed = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        raise Refused("the API did not return JSON")
    if not isinstance(parsed, dict):
        raise Refused("unexpected API answer")
    return parsed


# ---------------------------------------------------------------- helpers

def clean(value):
    """Text from the service is untrusted: keep it on one printable line."""
    return "".join(c if c.isprintable() else " " for c in str(value))


def license_label(code, version):
    if not code:
        return "UNKNOWN LICENCE"
    if code == "pdm":
        return "Public Domain Mark"
    name = "CC0" if code == "cc0" else f"CC {code.upper()}"
    return f"{name} {version}" if version else name


def license_flags(code):
    parts = str(code).split("-")
    flags = []
    if "nc" in parts:
        flags.append("NC: not for commercial work")
    if "nd" in parts:
        flags.append("ND: do not edit")
    if "sa" in parts:
        flags.append("SA: share adaptations under the same licence")
    if code in ("sampling+", "nc-sampling+"):
        flags.append("sampling licence with its own conditions: read it")
    return flags


def audio_type(head, content_type=""):
    """Return the file extension matching the first bytes, or None."""
    kind = content_type.split(";")[0].strip().lower()
    if kind.startswith("text/") or kind.endswith(("json", "xml", "html")):
        return None
    if head[:3] == b"ID3":
        return ".mp3"
    if head[:4] == b"RIFF" and head[8:12] == b"WAVE":
        return ".wav"
    if head[:4] == b"FORM" and head[8:12] in (b"AIFF", b"AIFC"):
        return ".aiff"
    for magic, extension in ((b"OggS", ".ogg"), (b"fLaC", ".flac"), (b"MThd", ".mid"),
                             (b"\x1aE\xdf\xa3", ".webm")):
        if head.startswith(magic):
            return extension
    if head[4:8] == b"ftyp":
        return ".m4a"
    if len(head) >= 4 and head[0] == 0xFF:
        if head[1] in (0xF1, 0xF9):
            return ".aac"
        utf16_text = head[1] == 0xFE and head[3] == 0
        if (head[1] & 0xE0 == 0xE0 and head[1] & 0x18 != 0x08 and head[1] & 0x06
                and head[2] >> 4 != 15 and head[2] & 0x0C != 0x0C and not utf16_text):
            return ".mp3"
    return None


def safe_name(title, identifier, extension):
    stem = re.sub(r"[^\w\- ]+", "_", str(title or ""))
    stem = re.sub(r"[\s_]+", "_", stem).strip("_- ")[:60] or "audio"
    if stem.lower() in RESERVED:
        stem = "audio_" + stem
    name = f"{stem}-{identifier[:8].lower()}"
    # file systems limit bytes, not characters
    while len(name.encode("utf-8")) > 180:
        name = name[1:]
    return name + extension


def publish(temporary, final):
    """Move a finished temporary file into place without ever overwriting."""
    try:
        os.link(temporary, final)
    except FileExistsError:
        raise Refused(f"will not overwrite {final}")
    except OSError:  # file system without hard links
        if os.path.lexists(final):
            raise Refused(f"will not overwrite {final}")
        os.rename(temporary, final)
    else:
        os.remove(temporary)


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


# ---------------------------------------------------------------- commands

def search_url(args):
    query = {"q": args.query, "page_size": min(max(args.limit, 1), 20)}
    types = [name for wanted, name in ((args.commercial, "commercial"),
                                       (args.modify, "modification")) if wanted]
    if types:
        query["license_type"] = ",".join(types)
    for key in ("license", "category", "length", "source"):
        if getattr(args, key):
            query[key] = getattr(args, key)
    return API + "?" + urllib.parse.urlencode(query)


def format_results(data):
    results = data.get("results") or []
    lines = [f"{data.get('result_count', len(results))} results, showing {len(results)}"]
    for item in results:
        code = item.get("license")
        duration = item.get("duration")
        length = f"{duration / 1000:.1f} s" if duration else "length unknown"
        lines.append("")
        lines.append(clean(item.get("title") or "(no title)"))
        lines.append(clean(f"  id: {item.get('id')}"))
        lines.append(clean(
            f"  {license_label(code, item.get('license_version'))} | by "
            f"{item.get('creator') or 'unknown'} | {item.get('source')} | {length}"))
        if license_flags(code):
            lines.append("  ! " + "; ".join(license_flags(code)))
        lines.append(clean(f"  {item.get('foreign_landing_url')}"))
    lines.append("")
    lines.append("Nobody has listened to these files. Check the licence on the source "
                 "page. This is not legal advice.")
    return "\n".join(lines)


def download(identifier, out, opener, max_bytes=MAX_BYTES):
    if not UUID.match(identifier):
        raise Refused("the id must be the UUID shown by search")
    info = get_json(API + identifier + "/", opener)
    if not info.get("license") or not info.get("license_url"):
        raise Refused("this record has no licence information; not downloading")
    url = info.get("url")
    if not isinstance(url, str):
        raise Refused("this record has no download URL")
    os.makedirs(out, exist_ok=True)
    too_big = Refused(f"file is larger than the limit of {max_bytes} bytes")
    temporaries = []
    try:
        with fetch(url, opener) as response:
            try:
                declared = int(response.headers.get("Content-Length"))
            except (TypeError, ValueError):
                declared = None
            if declared is not None and declared > max_bytes:
                raise too_big
            digest, size, head = hashlib.sha256(), 0, b""
            handle, temporary = tempfile.mkstemp(suffix=".part", dir=out)
            temporaries.append(temporary)
            with os.fdopen(handle, "wb") as target:
                while True:
                    chunk = response.read(1 << 16)
                    if not chunk:
                        break
                    size += len(chunk)
                    if size > max_bytes:
                        raise too_big
                    head = (head + chunk[:16])[:16]
                    digest.update(chunk)
                    target.write(chunk)
            content_type = response.headers.get("Content-Type") or ""
        if declared is not None and size != declared:
            raise Refused("the download was cut short")
        extension = audio_type(head, content_type)
        if not extension:
            raise Refused("the downloaded content is not audio (error page?)")
        path = os.path.join(out, safe_name(info.get("title"), identifier, extension))
        record = {key: info.get(key) for key in RECORD_FIELDS}
        record.update(
            file=os.path.basename(path), download_url=url, sha256=digest.hexdigest(),
            downloaded=dt.datetime.now(dt.timezone.utc).date().isoformat())
        handle, temporary_record = tempfile.mkstemp(suffix=".part", dir=out)
        temporaries.append(temporary_record)
        with os.fdopen(handle, "w", encoding="utf-8") as target:
            json.dump(record, target, indent=2)
        for existing in (path, path + SUFFIX):
            if os.path.lexists(existing):
                raise Refused(f"will not overwrite {existing}")
        publish(temporary_record, path + SUFFIX)
        try:
            publish(temporary, path)
        except BaseException:
            os.remove(path + SUFFIX)
            raise
        return path, record
    except (OSError, http.client.HTTPException) as error:
        raise Refused(f"download failed: {error}")
    finally:
        for temporary in temporaries:
            if os.path.exists(temporary):
                os.remove(temporary)


def scan(folder):
    records, loose = [], []
    for root, folders, files in os.walk(folder):
        folders.sort()
        names = set(files)
        for name in sorted(files):
            path = os.path.join(root, name)
            shown = os.path.relpath(path, folder).replace(os.sep, "/")
            if name.endswith(SUFFIX):
                audio = name[:-len(SUFFIX)]
                try:
                    with open(path, encoding="utf-8-sig") as handle:
                        record = json.load(handle)
                    if not isinstance(record, dict) or not record.get("license"):
                        raise ValueError
                except (OSError, ValueError):
                    record = None
                state = "ok"
                if audio not in names:
                    state = "missing"
                elif record and record.get("sha256") != sha256_file(os.path.join(root, audio)):
                    state = "changed"
                records.append((shown[:-len(SUFFIX)], record, state))
            elif name + SUFFIX not in names:
                extension = os.path.splitext(name)[1].lower()
                with open(path, "rb") as handle:
                    head = handle.read(16)
                if extension in AUDIO_EXTENSIONS or audio_type(head):
                    loose.append(shown)
    return records, loose


def credits(folder):
    if not os.path.isdir(folder):
        raise Refused(f"not a folder: {folder}")
    records, loose = scan(folder)
    needed, free, other, warnings, attention = [], [], [], [], False
    for name, record, state in records:
        if state == "missing":
            warnings.append(f"{name}: licence record without its audio file (left out)")
            continue
        if record is None:
            loose.append(name)
            continue
        if state == "changed":
            warnings.append(f"{name}: differs from the downloaded file. If you edited it, "
                            "say so in the credit and check ND / SA.")
            attention = True
        code = str(record.get("license"))
        label = license_label(code, record.get("license_version"))
        if code in ("cc0", "pdm"):
            free.append(f"{name}: {label}")
        else:
            text = record.get("attribution") or (
                f"\"{record.get('title') or 'untitled'}\" by "
                f"{record.get('creator') or 'unknown creator'}, {label}, "
                f"{record.get('license_url') or ''}")
            line = f"{name}: {text} Source: {record.get('foreign_landing_url') or 'unknown'}"
            (needed if code.split("-")[0] == "by" else other).append(line)
        warnings.extend(f"{name}: {flag}" for flag in license_flags(code))
    lines = []
    for title, items in (("Credits (required, paste these)", needed),
                         ("Check the licence terms yourself", other),
                         ("No credit required", free),
                         ("Warnings", warnings),
                         ("Audio without a usable licence record (do not publish until "
                          "the licence is known)", loose)):
        if items:
            lines.append(title + ":")
            lines.extend(clean(f"- {item}") for item in items)
            lines.append("")
    if not lines:
        lines = ["No audio files or licence records found.", ""]
    lines.append("This is not legal advice.")
    return "\n".join(lines), 1 if (loose or attention) else 0


def build_parser():
    parser = argparse.ArgumentParser(prog="openverse.py", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    search = commands.add_parser("search", help="search for audio")
    search.add_argument("query")
    search.add_argument("--commercial", action="store_true", help="usable commercially")
    search.add_argument("--modify", action="store_true", help="may be adapted")
    search.add_argument("--license", help="comma list: " + ",".join(LICENSES))
    search.add_argument("--category", choices=["sound_effect", "music", "audiobook",
                                               "news", "podcast", "pronunciation"])
    search.add_argument("--length", choices=["shortest", "short", "medium", "long"])
    search.add_argument("--source", help="for example freesound")
    search.add_argument("--limit", type=int, default=10, help="1 to 20")
    search.add_argument("--json", action="store_true")
    get = commands.add_parser("get", help="download one result and its licence")
    get.add_argument("id")
    get.add_argument("--out", required=True)
    get.add_argument("--max-mb", type=int, default=MAX_BYTES // (1024 * 1024))
    commands.add_parser("credits", help="credits for a folder").add_argument("dir")
    return parser


def main(argv=None, opener=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    args = build_parser().parse_args(argv)
    try:
        if args.command == "credits":
            text, code = credits(args.dir)
            print(text)
            return code
        opener = opener or make_opener()
        if args.command == "search":
            if args.license and not set(args.license.split(",")) <= set(LICENSES):
                raise Refused("unknown licence code; use: " + ", ".join(LICENSES))
            data = get_json(search_url(args), opener)
            print(json.dumps(data, indent=2) if args.json else format_results(data))
        else:
            path, record = download(args.id, args.out, opener, args.max_mb * 1024 * 1024)
            label = license_label(record["license"], record["license_version"])
            print(f"Saved {path}")
            print(f"Licence record {path + SUFFIX}")
            print(clean(f"{label}: {record['attribution']}"))
            if license_flags(record["license"]):
                print("! " + "; ".join(license_flags(record["license"])))
            print("Nobody has listened to this file. This is not legal advice.")
        return 0
    except (Refused, OSError) as error:
        print(clean(f"Failed: {error}"), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
