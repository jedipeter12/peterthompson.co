"""Check this static site's local references and publication boundaries."""

from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
PAGES = (
    "index.html",
    "contact.html",
    "jp/index.html",
    "jpc/index.html",
    "pmt/index.html",
)
UNPUBLISHED_PAGES = {"kit.html", "jp/kit.html", "pmt/kit.html"}
EXPECTED_PUBLISH_RULES = (
    "*",
    "!index.html",
    "!contact.html",
    "!kit.html",
    "!assets/",
    "!assets/**",
    "!jp/",
    "!jp/**",
    "!jpc/",
    "!jpc/**",
    "!pmt/",
    "!pmt/**",
    "/kit.html",
    "/jp/kit.html",
    "/pmt/kit.html",
)
PUBLIC_SUFFIXES = {
    ".html", ".css", ".js", ".mjs", ".jpg", ".jpeg", ".png",
    ".webp", ".avif", ".gif", ".svg", ".ico", ".woff", ".woff2",
}
SECRET_PATTERNS = (
    re.compile(r"-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----"),
    re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9_]{30,}|github_pat_[A-Za-z0-9_]{30,})\b"),
    re.compile(r"\bsb_secret_[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
    re.compile(r"\bsk_live_[A-Za-z0-9]{20,}\b"),
)
TEXT_SUFFIXES = {".html", ".css", ".js", ".mjs", ".md", ".json", ".jsonc", ".py", ".yml", ".yaml", ".txt"}


def source_files():
    names = subprocess.check_output(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=ROOT,
    )
    return [Path(name.decode()) for name in names.split(b"\0") if name]


def protected_name(path):
    name = path.name.lower()
    return (
        (name.startswith(".env") and name != ".env.example")
        or (name.startswith(".dev.vars") and name != ".dev.vars.example")
        or name in {"credentials.json", "signing_keys.json", "id_rsa", "id_ed25519"}
        or path.suffix.lower() in {".key", ".pem", ".p12", ".pfx", ".jks", ".keystore"}
    )


def check_files(errors):
    for relative in source_files():
        path = ROOT / relative
        if not path.is_file():
            continue
        if protected_name(relative):
            errors.append(f"{relative}: credential filename must not be committed")
            continue
        if relative.parts[0] in {"assets", "jp", "jpc", "pmt"} and path.suffix.lower() not in PUBLIC_SUFFIXES:
            errors.append(f"{relative}: unexpected file type in a published directory")
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        content = path.read_text(encoding="utf-8")
        for line_number, line in enumerate(content.splitlines(), 1):
            if line.rstrip() != line:
                errors.append(f"{relative}:{line_number}: trailing whitespace")
        for pattern in SECRET_PATTERNS:
            for match in pattern.finditer(content):
                line = content.count("\n", 0, match.start()) + 1
                errors.append(f"{relative}:{line}: potential credential; value suppressed")


def check_publication(errors):
    path = ROOT / ".assetsignore"
    rules = [line.strip() for line in path.read_text().splitlines() if line.strip() and not line.lstrip().startswith("#")]
    if rules != list(EXPECTED_PUBLISH_RULES):
        errors.append(".assetsignore: publication rules differ from the reviewed allowlist and kit exclusions")
    config = (ROOT / "wrangler.jsonc").read_text()
    if not re.search(r'"directory"\s*:\s*"\."', config):
        errors.append("wrangler.jsonc: expected repository-root assets directory")


class SiteParser(HTMLParser):
    def __init__(self, page, errors):
        super().__init__(convert_charrefs=True)
        self.page = page
        self.errors = errors

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        line = self.getpos()[0]
        if tag == "img" and "alt" not in values:
            self.errors.append(f"{self.page}:{line}: image needs an alt attribute")
        if tag == "a" and values.get("target", "").lower() == "_blank":
            rel = set((values.get("rel") or "").lower().split())
            if not {"noopener", "noreferrer"}.issubset(rel):
                self.errors.append(f"{self.page}:{line}: new-tab link needs noopener noreferrer")
        for attr in (("href",) if tag in {"a", "link"} else ("src",) if tag in {"img", "script"} else ()):
            self.check_reference(values.get(attr), line)

    handle_startendtag = handle_starttag

    def check_reference(self, value, line):
        if not value or value.startswith("#"):
            return
        parsed = urlsplit(value)
        if parsed.scheme in {"http", "https", "mailto", "tel"} or parsed.netloc:
            return
        if parsed.scheme:
            self.errors.append(f"{self.page}:{line}: unsupported URL scheme")
            return
        target = ROOT / unquote(parsed.path).lstrip("/") if parsed.path.startswith("/") else ROOT / self.page.parent / unquote(parsed.path)
        target = target.resolve()
        if not target.is_relative_to(ROOT):
            self.errors.append(f"{self.page}:{line}: local link escapes repository")
            return
        if target.is_dir():
            target /= "index.html"
        if self.page.as_posix() in PAGES and target.relative_to(ROOT).as_posix() in UNPUBLISHED_PAGES:
            self.errors.append(f"{self.page}:{line}: public page links to unpublished Kit page: {value}")
            return
        if not target.is_file():
            self.errors.append(f"{self.page}:{line}: missing local target: {value}")


def check_pages(errors):
    for name in PAGES:
        page = Path(name)
        path = ROOT / page
        if not path.is_file():
            errors.append(f"{page}: expected public page is missing")
            continue
        parser = SiteParser(page, errors)
        parser.feed(path.read_text(encoding="utf-8"))


def main():
    errors = []
    check_files(errors)
    check_publication(errors)
    check_pages(errors)
    if errors:
        raise SystemExit("\n".join(errors))
    print("Site checks passed")


if __name__ == "__main__":
    main()
