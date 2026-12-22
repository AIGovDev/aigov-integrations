"""Validate the public-reference evidence catalog and render a deterministic Markdown view."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import tarfile
import json
from pathlib import Path
import re
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
FIELDS = {
    "id", "name", "category", "repository", "commit", "reference_visibility",
    "upstream_version", "upstream_revision", "core_revision", "python",
    "postgres", "outcome", "test_count", "scope", "limitations", "evidence",
    "source_files", "test_status", "upstream_submission", "independent_evaluation",
    "production_tested",
}
BUNDLED_FIELDS = {"point","id","name","upstream_version","upstream_revision","source_pin_url","core_revision","runtime","test_count","outcome","scope","limitations","archive","archive_sha256","reviewed_archive_sha256","result_evidence_path","new_code_license","prior_harness_notice","test_status","upstream_submission","independent_evaluation","production_tested"}
STATUSES = {
    "not_submitted": "Not submitted",
    "open_pr": "Open PR (not merged)",
    "open_issue": "Open issue",
    "unanswered_question": "Unanswered question",
    "no_replies_discussion": "Discussion, no replies",
    "closed": "Closed (see source)",
    "merged": "PR merged (not endorsement)",
    "answered": "Question answered (see source)",
    "unknown_status": "Status not independently confirmed",
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def full_sha(value):
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{40}", value) is not None


def github_url(value):
    if not isinstance(value, str):
        return False
    parsed = urlparse(value)
    return (parsed.scheme == "https" and parsed.netloc == "github.com"
            and parsed.path.startswith("/") and not parsed.query and not parsed.fragment)


def date(value):
    return dt.date.fromisoformat(value)


def validate(data):
    need(set(data) == {"schema_version", "snapshot_date", "scope", "core_repository", "entries", "bundled_entries", "case_study", "blocked_diagnostic"}, "invalid catalog fields")
    need(data["schema_version"] == "1.0", "unknown schema")
    need(data["core_repository"] == "https://github.com/AIGovDev/aigov-core", "unexpected core")
    snapshot = date(data["snapshot_date"])
    need(isinstance(data["scope"], str) and data["scope"].strip(), "missing catalog scope")
    need(isinstance(data["entries"], list) and bool(data["entries"]), "missing entries")
    seen = set()
    for entry in data["entries"]:
        need(set(entry) == FIELDS, "unknown or missing entry field")
        ident = entry["id"]
        need(isinstance(ident, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]*", ident) is not None, "invalid id")
        need(ident not in seen, "duplicate entry: " + ident)
        seen.add(ident)
        need(github_url(entry["repository"]), "invalid repository")
        need(entry["repository"] == f"https://github.com/AIGovDev/aigov-{ident}", "repository id mismatch")
        need(full_sha(entry["commit"]) and full_sha(entry["core_revision"]), "non-full commit pin")
        need(entry["upstream_revision"] is None or full_sha(entry["upstream_revision"]), "invalid upstream revision")
        need(entry["reference_visibility"] == "public", "unverified/private reference")
        need(entry["test_status"] == "reported_pass_public_evidence", "unverified test evidence")
        need(entry["production_tested"] is False and entry["independent_evaluation"] is False, "unsupported production or independent claim")
        for field in ("name", "category", "upstream_version", "scope", "limitations", "outcome"):
            need(isinstance(entry[field], str) and entry[field].strip(), f"empty {field}")
        for field in ("python", "postgres"):
            need(entry[field] is None or (isinstance(entry[field], str) and entry[field].strip()), f"invalid {field}")
        n = entry["test_count"]
        need(n is None or (type(n) is int and n >= 1), "invalid case count")
        for field, minimum in (("evidence", 2), ("source_files", 1)):
            refs = entry[field]
            need(isinstance(refs, list) and len(refs) >= minimum, "missing " + field)
            paths = set()
            for item in refs:
                need(set(item) == {"path", "url", "blob_sha"}, "invalid reference fields")
                path = item["path"]
                need(isinstance(path, str) and path and not path.startswith("/") and all(part not in ("", ".", "..") for part in path.split("/")), "invalid evidence path")
                need(path not in paths, "duplicate evidence path")
                paths.add(path)
                need(full_sha(item["blob_sha"]), "missing source blob hash")
                need(item["url"] == f"{entry['repository']}/blob/{entry['commit']}/{path}", "evidence not pinned to reference commit")
            if field == "evidence":
                need("README.md" in paths and len(paths - {"README.md"}) >= 1, "missing recorded result")
        up = entry["upstream_submission"]
        need(set(up) == {"url", "status", "checked_date"}, "invalid upstream fields")
        need(up["status"] in STATUSES, "unsupported upstream status")
        need(date(up["checked_date"]) <= snapshot, "future status observation")
        need((up["status"] == "not_submitted" and up["url"] is None)
             or (up["status"] != "not_submitted" and github_url(up["url"])), "inconsistent upstream submission")
    validate_diagnostic(data['blocked_diagnostic'], snapshot)
    need(16 not in {row['point'] for row in data['bundled_entries']}, 'blocked ClearML falsely included as verified')
    return len(seen) + validate_bundles(data['bundled_entries'], snapshot) + validate_bundles([data['case_study']], snapshot, allowed_points=(29,))


def sha256(value):
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) is not None


def validate_bundles(rows, snapshot, allowed_points=range(1,28)):
    need(isinstance(rows, list), "invalid bundled entries")
    seen = set()
    for row in rows:
        need(set(row) == BUNDLED_FIELDS, "invalid bundled fields")
        point = row["point"]
        need(type(point) is int and point in allowed_points and point not in seen, "duplicate or invalid bundle point")
        seen.add(point)
        ident = row["id"]
        need(isinstance(ident, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]*", ident) is not None, "invalid bundle identifier")
        need(row["archive"] == f"example-{point:02d}-{ident}.tar.gz", "bundle filename mismatch")
        need(sha256(row["archive_sha256"]) and sha256(row["reviewed_archive_sha256"]), "invalid archive digest")
        need(full_sha(row["core_revision"]), "non-full core pin")
        need(row["upstream_revision"] is None or full_sha(row["upstream_revision"]), "invalid bundled source revision")
        need(isinstance(row["source_pin_url"], str) and row["source_pin_url"].startswith("https://"), "invalid public source pin")
        need(type(row["test_count"]) is int and row["test_count"] >= 1, "invalid bundle test count")
        for field in ("name", "upstream_version", "runtime", "outcome", "scope", "limitations", "result_evidence_path", "prior_harness_notice"):
            need(isinstance(row[field], str) and row[field].strip(), "missing bundle " + field)
        need(row["test_status"] == "local_test_pass_package_verified", "unverified bundle")
        need(row["production_tested"] is False and row["independent_evaluation"] is False, "unsupported bundled security claim")
        need(row["new_code_license"] == "AGPL-3.0-only", "bundle code license mismatch")
        up = row["upstream_submission"]
        need(set(up) == {"url", "status", "checked_date"}, "invalid bundled upstream fields")
        need(up["status"] in STATUSES, "unsupported bundled upstream status")
        need(date(up["checked_date"]) <= snapshot, "future bundled submission observation")
        need((up["status"] == "not_submitted" and up["url"] is None) or (up["status"] != "not_submitted" and github_url(up["url"])), "inconsistent bundled upstream submission")
        archive = ROOT / row["archive"]
        need(archive.is_file(), "missing bundle")
        need(hashlib.sha256(archive.read_bytes()).hexdigest() == row["archive_sha256"], "bundle archive checksum mismatch")
        files = {}
        with tarfile.open(archive, "r:gz") as t:
            for m in t.getmembers():
                need(m.isfile() and not m.name.startswith("/") and not any(part in ("", ".", "..") for part in m.name.split("/")), "unsafe member in bundle")
                need(m.name not in files and m.size <= 250000, "duplicate or oversized entry")
                files[m.name] = t.extractfile(m).read()
        need(set(["README.md","MANIFEST.sha256","LICENSE-CODE","LICENSE-SCOPE.md",row["result_evidence_path"]]).issubset(files), "missing bundle evidence/notice")
        checks = {}
        for line in files["MANIFEST.sha256"].decode().splitlines():
            match = re.fullmatch(r"([a-f0-9]{64})  (.+)", line)
            need(match is not None and match[2] not in checks, "invalid bundle inner manifest")
            checks[match[2]] = match[1]
        need(set(checks) == set(files) - {"MANIFEST.sha256"}, "bundle manifest coverage mismatch")
        need(all(hashlib.sha256(files[path]).hexdigest() == value for path, value in checks.items()), "bundle content checksum mismatch")
    return len(seen)


def validate_diagnostic(row, snapshot):
    fields = {"point","name","upstream_version","source_pin_url","runtime","outcome","scope","limitations","archive","archive_sha256","reviewed_archive_sha256","result_evidence_path","new_code_license","diagnostic_status","integrated_core_tests","clean_reproductions","upstream_submission","known_upstream_issue"}
    need(set(row) == fields, "invalid diagnostic fields")
    need(row["point"] == 16 and row["diagnostic_status"] == "blocked_native_sdk", "incorrect diagnostic classification")
    need(row["integrated_core_tests"] == 0 and row["clean_reproductions"] == 3, "diagnostic cannot count as integrated tests")
    need(row["upstream_version"] == "2.4.2", "unexpected diagnostic version")
    need(row["result_evidence_path"] == "results.txt", "missing diagnosis result")
    issue = row["known_upstream_issue"]
    need(set(issue) == {"url","reproduction_comment","maintenance_comment","status","checked_date"} and issue["status"] == "fix_announced_for_next_release", "missing known-issue provenance")
    need(issue["url"] == "https://github.com/clearml/clearml/issues/1243" and all(issue[x].startswith(issue["url"] + "#issuecomment-") for x in ("reproduction_comment","maintenance_comment")), "invalid known-issue links")
    need(date(issue["checked_date"]) <= snapshot, "future known-issue observation")
    need(row["new_code_license"] == "AGPL-3.0-only", "diagnostic license mismatch")
    need(row["archive"] == "diagnostic-16-clearml-offline.tar.gz" and sha256(row["archive_sha256"]) and sha256(row["reviewed_archive_sha256"]), "invalid diagnosis archive metadata")
    up = row["upstream_submission"]
    need(set(up) == {"url","status","checked_date"} and up["status"] in {"not_submitted","open_issue","closed","unknown_status"}, "invalid diagnostic issue status")
    need(date(up["checked_date"]) <= snapshot, "future diagnostic observation")
    need((up["status"] == "not_submitted" and up["url"] is None) or (up["status"] != "not_submitted" and github_url(up["url"])), "inconsistent diagnostic issue")
    archive = ROOT / row["archive"]
    need(archive.is_file() and hashlib.sha256(archive.read_bytes()).hexdigest() == row["archive_sha256"], "diagnostic archive checksum mismatch")
    with tarfile.open(archive, "r:gz") as t:
        files = {}
        for m in t.getmembers():
            need(m.isfile() and "/" not in m.name and m.name not in files and m.size <= 250000, "unsafe diagnostic member")
            files[m.name] = t.extractfile(m).read()
    need(set(files) == {"README.md","MANIFEST.sha256","repro.py","results.txt","requirements-tested.txt","LICENSE-CODE","LICENSE-SCOPE.md"}, "unexpected diagnostic file tree")
    checks = {}
    for line in files["MANIFEST.sha256"].decode().splitlines():
        match = re.fullmatch(r"([a-f0-9]{64})  (.+)", line)
        need(match is not None and match[2] not in checks, "invalid diagnostic manifest")
        checks[match[2]] = match[1]
    need(set(checks) == set(files)-{"MANIFEST.sha256"} and all(hashlib.sha256(files[path]).hexdigest() == value for path, value in checks.items()), "diagnostic manifest mismatch")


def safe(text):
    return str(text).replace("|", r"\|").replace("\n", " ")


def render(data):
    validate(data)
    lines = [
        "# Compatibility and public evidence snapshot", "",
        f"Checked: **{data['snapshot_date']}**.", "",
        data["scope"], "",
        "These are scoped local synthetic references, not supported product matrices or independent results. Versions are tested pins, not broad version ranges. No row implies upstream recognition. Test counts are deliberately not aggregated.", "",
        "| Reference | Tested dependency | Reported evidence | Upstream submission |",
        "|---|---|---|---|",
    ]
    for row in data["entries"]:
        u = row["upstream_submission"]
        status = STATUSES[u["status"]]
        if u["url"]:
            status = f"[{status}]({u['url']})"
        lines.append(f"| [{safe(row['name'])}]({row['repository']}/tree/{row['commit']}) | {safe(row['upstream_version'])} | {safe(row['outcome'])} | {status} |")
    for row in data["entries"]:
        lines += ["", f"## {row['name']}", "", f"- Repository: [{row['commit']}]({row['repository']}/tree/{row['commit']})",
                  f"- Dependency pin: {row['upstream_version']}; source: {row['upstream_revision'] or 'not recorded (package version pin)'}",
                  f"- Core source: [{row['core_revision']}]({data['core_repository']}/tree/{row['core_revision']})",
                  f"- Python: {row['python'] or 'not recorded'}; local PostgreSQL: {row['postgres'] or 'not recorded'}",
                  f"- Scope: {row['scope']}", f"- Observed result: {row['outcome']}", f"- Limitations: {row['limitations']}",
                  "- Public evidence: " + ", ".join(f"[{f['path']}]({f['url']})" for f in row["evidence"]),
                  "- Verified pinned integration source: " + ", ".join(f"[{f['path']}]({f['url']})" for f in row["source_files"])]
    lines += ["", "# Bundled local reference examples", "", "The following authored local reference packages are distributed with this hub. Their internal manifests and archive hashes were checked against reviewed source. The reported tests were performed on the specified fixtures; the catalog validator does not independently rerun those tests. These links do not imply upstream recognition.", "", "| Point | Reference bundle | Tested dependency | Reported tests | Upstream submission |", "|---:|---|---|---:|---|"]
    for row in data["bundled_entries"]:
        u = row["upstream_submission"]
        status = STATUSES[u["status"]]
        if u["url"]:
            status = f"[{status}]({u['url']})"
        lines.append(f"| {row['point']} | [{row['name']}]({row['archive']}) | {safe(row['upstream_version'])} | {row['test_count']} | {status} |")
    for row in data["bundled_entries"]:
        lines += ["", f"## {row['point']}. {row['name']}", "", f"- Download: [{row['archive']}]({row['archive']})", f"- Distributed archive SHA-256: `{row['archive_sha256']}`", f"- Original reviewed archive SHA-256: `{row['reviewed_archive_sha256']}` (preserved source/test/results; license and README publication wording updated)", f"- Official pinned {row['upstream_version']}: [dependency source]({row['source_pin_url']}); source revision: {row['upstream_revision'] or 'not recorded (release/package pin)'}", f"- Native [Core revision]({data['core_repository']}/tree/{row['core_revision']}): `{row['core_revision']}`; {row['runtime']}", f"- Scope: {row['scope']}", f"- Reported result: {row['outcome']}", f"- Limitations: {row['limitations']}", f"- Public result evidence in bundle: `{row['result_evidence_path']}`", f"- Existing harness notice: {row['prior_harness_notice']}"]
    cs = data["case_study"]
    lines += ["", "# Separate combined lifecycle case study", "", f"- Download: [{cs['archive']}]({cs['archive']}) and [case-study runbook](ML-LIFECYCLE.md)", f"- Distributed archive SHA-256: `{cs['archive_sha256']}`", f"- Original reviewed archive SHA-256: `{cs['reviewed_archive_sha256']}`", f"- Exact tested versions: {cs['upstream_version']}", f"- Scope: {cs['scope']}", f"- Reported result: {cs['outcome']}", f"- Limitations: {cs['limitations']}", f"- Public result evidence in bundle: `{cs['result_evidence_path']}`"]
    d = data["blocked_diagnostic"]
    lines += ["", "# Blocked integration — ClearML (not counted as verified)", "", f"- Download the standalone negative reproduction and native control: [{d['archive']}]({d['archive']}).", f"- Distributed archive SHA-256: `{d['archive_sha256']}`", f"- Original reviewed archive SHA-256: `{d['reviewed_archive_sha256']}`", f"- Actual SDK version: {d['upstream_version']}; [official package]({d['source_pin_url']})", f"- Observation: {d['outcome']}", f"- Scope: {d['scope']}", f"- Limitations: {d['limitations']}", "- Three archived clean native reproductions, plus one later SDK-only clean repeat; zero Core integration tests. No supported successful ClearML registry integration is claimed.", "- Already-known [upstream issue #1243](" + d["known_upstream_issue"]["url"] + "); [reported reproduction](" + d["known_upstream_issue"]["reproduction_comment"] + "); [maintainer statement](" + d["known_upstream_issue"]["maintenance_comment"] + ") dated 15 December 2026 confirms a merged fix intended for the next release. Pinned 2.4.2 predates this; no duplicate issue was filed."]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["validate", "render"])
    opts = parser.parse_args()
    data = json.loads((ROOT / "compatibility.json").read_text())
    count = validate(data)
    if opts.command == "render":
        (ROOT / "COMPATIBILITY.md").write_text(render(data))
    print(f"Verified catalog metadata and package checks: {len(data['entries'])} linked public references, {len(data['bundled_entries'])} bundled local references and one separate combined case-study bundle.")


if __name__ == "__main__":
    main()
