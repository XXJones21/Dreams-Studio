"""Run Comfy Cloud workflows with an API key, without the MCP connector.

The key never goes into a prompt, a workflow JSON, a run record or a commit.
It lives in Windows Credential Manager (via keyring), one entry per profile,
or in the COMFY_CLOUD_API_KEY environment variable for a one-off shell.

    python scripts/comfy_cloud.py set-key --profile new      # hidden prompt, then checks the key
    python scripts/comfy_cloud.py check --profile new
    python scripts/comfy_cloud.py profiles
    python scripts/comfy_cloud.py upload refs/slide-key-LOCKED.png --profile new
    python scripts/comfy_cloud.py run graph.json --profile new --out takes/x \
        --upload 1.image=refs/slide-key-LOCKED.png --set 8.model.duration=15 --yes
    python scripts/comfy_cloud.py status <job_id> --profile new
    python scripts/comfy_cloud.py fetch <job_id> --profile new --out takes/x
    python scripts/comfy_cloud.py delete-key --profile new

Comfy Router (https://api.comfy.org, same key), native request bodies per model.
In the body, a string "@file:path/to/image.png" is sent inline as a data: URL, and
"@b64:path" as raw base64 (Gemini inlineData.data). Paths are relative to the body file.
    python scripts/comfy_cloud.py router vertexai/gemini-nano-banana-pro-3 body.json --estimate --profile new
    python scripts/comfy_cloud.py router vertexai/gemini-nano-banana-pro-3 body.json --out takes/x --yes --profile new

`run` and `router` spend credits, so they refuse to submit without --yes.
Pick the default profile with COMFY_PROFILE; otherwise it is "default".
Docs: https://docs.comfy.org/development/cloud/api-reference
"""
import argparse
import base64
import datetime as dt
import mimetypes
import uuid
import getpass
import json
import os
import sys
import time

import requests

BASE_URL = "https://cloud.comfy.org"
ROUTER_URL = "https://api.comfy.org/v2/models"
SERVICE = "comfy-cloud-api"
INDEX_USER = "__profiles__"
TERMINAL = {"success", "error", "non_retryable_error", "lost", "cancelled"}


# ---------- key storage ----------

def _keyring():
    try:
        import keyring
        return keyring
    except ImportError:
        return None


def profile_names():
    kr = _keyring()
    raw = kr.get_password(SERVICE, INDEX_USER) if kr else None
    return json.loads(raw) if raw else []


def get_key(profile):
    env = os.environ.get("COMFY_CLOUD_API_KEY")
    if env:
        return env.strip()
    kr = _keyring()
    key = kr.get_password(SERVICE, profile) if kr else None
    if not key:
        sys.exit(f"No API key for profile '{profile}'. Run: python scripts/comfy_cloud.py set-key --profile {profile}")
    return key


def set_key(profile):
    kr = _keyring()
    if not kr:
        sys.exit("keyring is not installed (pip install keyring), or set COMFY_CLOUD_API_KEY for this shell instead.")
    key = getpass.getpass(f"Paste the Comfy API key for profile '{profile}' (input is hidden): ").strip()
    if not key:
        sys.exit("No key entered; nothing saved.")
    if not key.startswith("comfyui-"):
        print("Note: Comfy keys usually start with 'comfyui-'. Saving anyway.")
    kr.set_password(SERVICE, profile, key)
    names = profile_names()
    if profile not in names:
        kr.set_password(SERVICE, INDEX_USER, json.dumps(names + [profile]))
    print(f"Saved to Windows Credential Manager as '{SERVICE}/{profile}'.")
    check(profile)


def delete_key(profile):
    kr = _keyring()
    try:
        kr.delete_password(SERVICE, profile)
    except Exception:
        sys.exit(f"No stored key for profile '{profile}'.")
    kr.set_password(SERVICE, INDEX_USER, json.dumps([p for p in profile_names() if p != profile]))
    print(f"Deleted the key for profile '{profile}'.")


# ---------- HTTP ----------

class Cloud:
    def __init__(self, profile):
        self.profile = profile
        self._key = get_key(profile)

    def _h(self, json_body=True):
        h = {"X-API-Key": self._key}
        if json_body:
            h["Content-Type"] = "application/json"
        return h

    def _check(self, r, what):
        if r.status_code == 401:
            sys.exit(f"{what}: 401, the key for profile '{self.profile}' was rejected.")
        if r.status_code in (402, 429):
            sys.exit(f"{what}: {r.status_code}, out of credits or no active subscription on profile '{self.profile}'.\n{r.text[:500]}")
        if not r.ok:
            sys.exit(f"{what}: HTTP {r.status_code}\n{r.text[:2000]}")
        return r

    def user(self):
        return self._check(requests.get(f"{BASE_URL}/api/user", headers=self._h(), timeout=30), "check").json()

    def upload(self, path):
        with open(path, "rb") as f:
            r = requests.post(f"{BASE_URL}/api/upload/image", headers=self._h(False),
                              files={"image": (os.path.basename(path), f)}, data={"type": "input"}, timeout=600)
        return self._check(r, f"upload {path}").json()["name"]

    def submit(self, graph):
        body = {"prompt": graph, "extra_data": {"api_key_comfy_org": self._key}}  # partner nodes bill this account
        r = requests.post(f"{BASE_URL}/api/prompt", headers=self._h(), json=body, timeout=120)
        return self._check(r, "submit").json()["prompt_id"]

    def status(self, job_id):
        r = requests.get(f"{BASE_URL}/api/job/{job_id}/status", headers=self._h(), timeout=30)
        return self._check(r, "status").json().get("status")

    def job(self, job_id):
        return self._check(requests.get(f"{BASE_URL}/api/jobs/{job_id}", headers=self._h(), timeout=60), "job").json()

    def download(self, filename, out_path, ftype="output"):
        # Do not follow the redirect with the key attached; the signed URL carries its own auth.
        r = requests.get(f"{BASE_URL}/api/view", headers=self._h(),
                         params={"filename": filename, "type": ftype}, allow_redirects=False, timeout=60)
        if r.status_code != 302:
            self._check(r, f"download {filename}")
            sys.exit(f"download {filename}: expected a redirect, got {r.status_code}")
        with requests.get(r.headers["Location"], stream=True, timeout=600) as s:
            s.raise_for_status()
            with open(out_path, "wb") as f:
                for chunk in s.iter_content(1 << 20):
                    f.write(chunk)


# ---------- commands ----------

def check(profile):
    u = Cloud(profile).user()
    # Print only non-identifying fields; the account's name and email stay out of logs.
    safe = {k: u[k] for k in ("status", "subscription_tier", "tier", "plan") if k in u}
    print(f"Key for profile '{profile}' works.", json.dumps(safe) if safe else "")


def parse_value(v):
    try:
        return json.loads(v)
    except ValueError:
        return v


def apply_sets(graph, sets):
    for s in sets:
        addr, _, value = s.partition("=")
        node, _, inp = addr.partition(".")
        if node not in graph or not inp:
            sys.exit(f"--set {s}: no node '{node}' in the graph (use NODE.input=value)")
        graph[node]["inputs"][inp] = parse_value(value)


def output_files(outputs):
    for node_id, node_out in (outputs or {}).items():
        for items in node_out.values():
            if isinstance(items, list):
                for it in items:
                    if isinstance(it, dict) and it.get("filename"):
                        yield node_id, it


def fetch(cloud, job_id, out_dir):
    job = cloud.job(job_id)
    os.makedirs(out_dir, exist_ok=True)
    saved = []
    for node_id, it in output_files(job.get("outputs")):
        if it.get("type") == "temp":
            continue
        dest = os.path.join(out_dir, it["filename"].replace("/", "_"))
        cloud.download(it["filename"], dest, it.get("type", "output"))
        saved.append({"node": node_id, "cloud_name": it["filename"], "file": dest})
        print("saved", dest)
    return job, saved


def wait(cloud, job_id, timeout):
    start, last = time.time(), None
    while time.time() - start < timeout:
        st = cloud.status(job_id)
        if st != last:
            print(f"[{int(time.time() - start)}s] {st}")
            last = st
        if st in TERMINAL:
            return st
        time.sleep(5)
    sys.exit(f"Timed out after {timeout}s; the job is still running. Fetch it later: fetch {job_id}")


def record(out_dir, entry):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "runs.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def run(args):
    with open(args.graph, encoding="utf-8") as f:
        graph = json.load(f)
    cloud = Cloud(args.profile)
    uploaded = {}
    for u in args.upload:
        addr, _, path = u.partition("=")
        if path not in uploaded:
            uploaded[path] = cloud.upload(path)
            print("uploaded", path, "->", uploaded[path])
        args.set.append(f"{addr}={json.dumps(uploaded[path])}")
    apply_sets(graph, args.set)
    if args.save_graph:
        with open(args.save_graph, "w", encoding="utf-8") as f:
            json.dump(graph, f, indent=1)
    if not args.yes:
        sys.exit("Not submitted: this spends credits. Re-run with --yes once the spend is approved.")
    job_id = cloud.submit(graph)
    print("submitted", job_id, "on profile", args.profile)
    entry = {"time": dt.datetime.now().isoformat(timespec="seconds"), "profile": args.profile, "job_id": job_id,
             "graph": os.path.abspath(args.graph), "label": args.label, "sets": args.set, "uploads": uploaded}
    out = args.out or "."
    record(out, {**entry, "status": "submitted"})
    if args.no_wait:
        return
    entry["status"] = wait(cloud, job_id, args.timeout)
    if entry["status"] == "success":
        entry["outputs"] = fetch(cloud, job_id, out)[1]
    else:
        job = cloud.job(job_id)
        entry["error"] = job.get("execution_error")
        print("job ended:", entry["status"], json.dumps(entry["error"])[:1500])
    record(out, entry)


# ---------- Comfy Router ----------

def inline_files(node, base_dir):
    """Replace "@file:path" strings with data: URLs (images and audio only; Router wants videos as public URLs)."""
    if isinstance(node, dict):
        return {k: inline_files(v, base_dir) for k, v in node.items()}
    if isinstance(node, list):
        return [inline_files(v, base_dir) for v in node]
    if isinstance(node, str) and node.startswith(("@file:", "@b64:")):
        path = os.path.join(base_dir, node[6:] if node.startswith("@file:") else node[5:])
        with open(path, "rb") as f:
            data = base64.b64encode(f.read()).decode()
        if node.startswith("@b64:"):  # raw base64, e.g. Gemini inlineData.data
            return data
        return f"data:{mimetypes.guess_type(path)[0] or 'application/octet-stream'};base64," + data
    return node


def save_router_result(result, out_dir, stem):
    """Save inline images (Gemini inlineData) and download any http(s) media URLs in a Router result."""
    os.makedirs(out_dir, exist_ok=True)
    saved, n = [], 0

    def walk(node):
        nonlocal n
        if isinstance(node, dict):
            inline = node.get("inlineData") or node.get("inline_data")
            if isinstance(inline, dict) and inline.get("data"):
                n += 1
                ext = mimetypes.guess_extension(inline.get("mimeType") or inline.get("mime_type") or "image/png") or ".png"
                dest = os.path.join(out_dir, f"{stem}_{n}{ext}")
                with open(dest, "wb") as f:
                    f.write(base64.b64decode(inline["data"]))
                saved.append(dest)
                node = {k: v for k, v in node.items() if k not in ("inlineData", "inline_data")}
            for k, v in node.items():
                if isinstance(v, str) and v.startswith("http") and k.lower().endswith("url"):
                    n += 1
                    ext = os.path.splitext(v.split("?")[0])[1] or ".bin"
                    dest = os.path.join(out_dir, f"{stem}_{n}{ext}")
                    with requests.get(v, stream=True, timeout=600) as s:  # result links carry their own auth
                        s.raise_for_status()
                        with open(dest, "wb") as f:
                            for chunk in s.iter_content(1 << 20):
                                f.write(chunk)
                    saved.append(dest)
                else:
                    walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(result)
    for s in saved:
        print("saved", s)
    return saved


def router(args):
    with open(args.body, encoding="utf-8") as f:
        body = inline_files(json.load(f), os.path.dirname(os.path.abspath(args.body)))
    key = get_key(args.profile)
    h = {"X-API-Key": key, "Content-Type": "application/json"}
    url = f"{ROUTER_URL}/{args.model}"
    if args.estimate:
        r = requests.post(f"{url}/estimate", headers=h, json=body, timeout=60)
        print(r.status_code, r.text[:1000])
        return
    if not args.yes:
        sys.exit("Not submitted: this spends credits. Re-run with --yes once the spend is approved.")
    r = requests.post(f"{url}/requests", headers={**h, "Idempotency-Key": str(uuid.uuid4())}, json=body, timeout=300)
    if r.status_code != 201:
        sys.exit(f"router submit: HTTP {r.status_code}\n{r.text[:2000]}")
    rid = r.json()["request_id"]
    print("submitted", args.model, rid, "on profile", args.profile)
    out = args.out or "."
    entry = {"time": dt.datetime.now().isoformat(timespec="seconds"), "profile": args.profile, "provider": "router",
             "model": args.model, "request_id": rid, "body": os.path.abspath(args.body), "label": args.label}
    record(out, {**entry, "status": "submitted"})  # so an interrupted run can still be collected (24 h)
    start, last = time.time(), None
    while True:
        s = requests.get(f"{url}/requests/{rid}/status", headers=h, timeout=60)
        st = s.json() if s.ok else {"status": f"HTTP {s.status_code}"}
        if st.get("status") != last:
            print(f"[{int(time.time() - start)}s] {st.get('status')} queue={st.get('queue_position')}")
            last = st.get("status")
        if st.get("status") == "COMPLETED":
            break
        if time.time() - start > args.timeout:
            record(out, entry)
            sys.exit(f"Timed out; collect later with the request id {rid} (results are kept 24 h).")
        time.sleep(min(max(float(s.headers.get("Retry-After", 5)), 2), 30))
    if st.get("error_type"):
        entry["error"] = st
        record(out, entry)
        sys.exit(f"router request failed: {json.dumps(st)[:1500]}")
    res = requests.get(f"{url}/requests/{rid}", headers=h, timeout=300)
    entry["credits_used"] = res.headers.get("X-Comfy-Credits-Used")
    if not res.ok:
        entry["error"] = {"http": res.status_code, "type": res.headers.get("X-Comfy-Error-Type"), "body": res.text[:1500]}
        record(out, entry)
        sys.exit(f"router result: HTTP {res.status_code}\n{res.text[:1500]}")
    result = res.json()
    entry["outputs"] = save_router_result(result, out, args.label or rid[:8])
    print("credits used:", entry["credits_used"] or "(not reported for this model)")
    record(out, entry)


def main():
    sys.stdout.reconfigure(line_buffering=True)  # logs stay current when output is redirected
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--profile", default=os.environ.get("COMFY_PROFILE", "default"))
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("set-key", "delete-key", "check", "profiles"):
        sub.add_parser(name)
    up = sub.add_parser("upload")
    up.add_argument("files", nargs="+")
    r = sub.add_parser("run")
    r.add_argument("graph", help="API-format workflow JSON")
    r.add_argument("--set", action="append", default=[], metavar="NODE.input=value")
    r.add_argument("--upload", action="append", default=[], metavar="NODE.input=local_path")
    r.add_argument("--out", help="folder for outputs and runs.jsonl")
    r.add_argument("--label", default="")
    r.add_argument("--save-graph", help="write the final graph (cloud file names filled in) here")
    r.add_argument("--yes", action="store_true", help="approve the spend and submit")
    r.add_argument("--no-wait", action="store_true")
    r.add_argument("--timeout", type=int, default=1800)
    ro = sub.add_parser("router")
    ro.add_argument("model", help="e.g. vertexai/gemini-nano-banana-pro-3 or wan/happywan")
    ro.add_argument("body", help="native request body JSON; '@file:path' strings are inlined")
    ro.add_argument("--estimate", action="store_true", help="price the call only")
    ro.add_argument("--out")
    ro.add_argument("--label", default="")
    ro.add_argument("--yes", action="store_true")
    ro.add_argument("--timeout", type=int, default=1800)
    for name in ("status", "fetch"):
        s = sub.add_parser(name)
        s.add_argument("job_id")
        if name == "fetch":
            s.add_argument("--out", default=".")
    # Let --profile go after the subcommand too.
    argv = sys.argv[1:]
    if "--profile" in argv[1:]:
        i = argv.index("--profile", 1)
        argv = argv[i:i + 2] + argv[:i] + argv[i + 2:]
    args = p.parse_args(argv)

    if args.cmd == "set-key":
        set_key(args.profile)
    elif args.cmd == "delete-key":
        delete_key(args.profile)
    elif args.cmd == "check":
        check(args.profile)
    elif args.cmd == "profiles":
        print("\n".join(profile_names()) or "(no stored profiles)")
    elif args.cmd == "upload":
        c = Cloud(args.profile)
        for f in args.files:
            print(f, "->", c.upload(f))
    elif args.cmd == "run":
        run(args)
    elif args.cmd == "router":
        router(args)
    elif args.cmd == "status":
        print(Cloud(args.profile).status(args.job_id))
    elif args.cmd == "fetch":
        fetch(Cloud(args.profile), args.job_id, args.out)


if __name__ == "__main__":
    main()
