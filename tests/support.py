"""기능 중심 테스트의 공통 부품.

지키는 것은 「옳은 동작」이 아니라 「2022년 원본(태그 legacy-start, .venv)의 지금 동작」이다.
확인은 유저가 보는 글 · 순서 · 링크로 한다. HTML 태그 · 클래스 이름이 바뀌어도 깨지지 않게
화면을 영역(메뉴 · 본문 · 안내 · 쪽 경로 · 푸터)으로 나눠 글과 링크만 꺼낸다.
"""
import contextlib
import datetime
import difflib
import io
import json
import shutil
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

from django.core.management import call_command
from django.test import override_settings

TESTS_DIR = Path(__file__).resolve().parent
EXPECTED_DIR = TESTS_DIR / "expected"  # 원본이 낸 출력. 고치지 않는다(CLAUDE.md 「폴더 규칙」).


# ---------------------------------------------------------------------------
# 화면(HTML)에서 유저가 보는 글과 링크만 꺼낸다
# ---------------------------------------------------------------------------

class _Doc(HTMLParser):
    VOID = frozenset("area base br col embed hr img input link meta param source track wbr".split())
    BLOCK = frozenset(
        "address article aside blockquote body br dd details div dl dt fieldset figcaption figure "
        "footer form h1 h2 h3 h4 h5 h6 header hr li main nav ol option p pre section select summary "
        "table tbody td textarea tfoot th thead tr ul".split()
    )
    SKIP = frozenset("script style noscript template".split())

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.title = []
        self._in_title = False
        self.text = {}
        self.links = {}
        self.buttons = []
        self.search_forms = []
        self._link = None
        self._button = None
        self._form = None

    # 영역: 화면의 어느 부분인가
    def _regions(self):
        found = set()
        for tag, attrs in self.stack:
            role = attrs.get("role", "")
            label = attrs.get("aria-label", "")
            if tag == "main":
                found.add("main")
            if role == "banner":
                found.add("banner")
            if tag == "footer":
                found.add("footer")
            if tag == "nav" and label.startswith("Primary"):
                found.add("menu")
            if tag == "nav" and label == "breadcrumb":
                found.add("breadcrumb")
            if role == "alertdialog":
                found.add("alert")
        return found

    def _sep(self):
        self._add(" ")

    def _add(self, data):
        for region in self._regions():
            self.text.setdefault(region, []).append(data)
        if self._link is not None:
            self._link["text"].append(data)
        if self._button is not None:
            self._button["text"].append(data)

    def handle_starttag(self, tag, attrs):
        d = {k: (v or "") for k, v in attrs}
        if tag == "title":
            self._in_title = True
        if tag not in self.VOID:
            self.stack.append((tag, d))
        if tag in self.BLOCK:
            self._sep()
        if tag == "a" and "href" in d:
            self._link = {"text": [], "href": d["href"], "regions": self._regions()}
        if tag == "button":
            self._button = {"text": [], "label": d.get("aria-label", ""), "regions": self._regions()}
        if tag == "form" and d.get("role") == "search":
            self._form = {"action": d.get("action", ""), "method": d.get("method", "get").lower(), "inputs": []}
            self.search_forms.append(self._form)
        if tag == "input" and self._form is not None:
            self._form["inputs"].append(
                {"name": d.get("name", ""), "placeholder": d.get("placeholder", "")}
            )

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                popped = self.stack[i:]
                del self.stack[i:]
                for p_tag, _ in reversed(popped):
                    self._on_close(p_tag)
                break

    def _on_close(self, tag):
        if tag == "title":
            self._in_title = False
        if tag in self.BLOCK:
            self._sep()
        if tag == "a" and self._link is not None:
            link = self._link
            self._link = None
            for region in link["regions"]:
                self.links.setdefault(region, []).append([_norm(link["text"]), link["href"]])
        if tag == "button" and self._button is not None:
            self.buttons.append(
                {
                    "label": self._button["label"],
                    "text": _norm(self._button["text"]),
                    "in_banner": "banner" in self._button["regions"],
                }
            )
            self._button = None
        if tag == "form":
            self._form = None

    def handle_data(self, data):
        if self._in_title:
            self.title.append(data)
            return
        if any(tag in self.SKIP for tag, _ in self.stack):
            return
        self._add(data)


def _norm(parts):
    return " ".join("".join(parts).split())


def parse_html(html):
    doc = _Doc()
    doc.feed(html)
    doc.close()
    return doc


def _path(location):
    """리다이렉트 주소에서 호스트를 떼고 경로와 쿼리만 남긴다."""
    parts = urlsplit(location)
    return parts.path + ("?" + parts.query if parts.query else "")


def page(client, url, **kwargs):
    """한 화면이 유저에게 보이는 것: 상태, 이동 주소, 제목, 안내, 쪽 경로, 본문 글과 링크."""
    return snapshot(client.get(url, **kwargs))


def snapshot(response):
    snap = {"status": response.status_code}
    if 300 <= response.status_code < 400:
        snap["redirect"] = _path(response["Location"])
        return snap
    content_type = response.get("Content-Type", "")
    if "html" not in content_type:
        return snap
    doc = parse_html(response.content.decode("utf-8"))
    snap["title"] = _norm(doc.title)
    snap["messages"] = _norm(doc.text.get("alert", []))
    snap["breadcrumb"] = _norm(doc.text.get("breadcrumb", []))
    snap["main"] = _norm(doc.text.get("main", []))
    snap["links"] = doc.links.get("main", [])
    return snap


def follow(client, url, limit=5):
    """이동 주소를 끝까지 따라가며 거친 주소와 마지막 화면을 돌려준다."""
    chain = []
    current = url
    response = client.get(current)
    for _ in range(limit):
        if not 300 <= response.status_code < 400:
            break
        target = _path(response["Location"])
        chain.append([response.status_code, target])
        current = target
        response = client.get(current)  # 안내 글은 한 번만 보이므로 마지막 응답을 다시 받지 않는다
    return {"chain": chain, "final_url": current, "page": snapshot(response)}


def header(client, url):
    """위 메뉴와 머리글: 로고 · 메뉴 글과 링크 · ☰ 단추 · 검색창."""
    response = client.get(url)
    doc = parse_html(response.content.decode("utf-8"))
    menu = doc.links.get("menu", [])
    return {
        "menu": menu,
        "banner_links": [link for link in doc.links.get("banner", []) if link not in menu],
        "buttons": [
            {"label": b["label"], "text": b["text"]} for b in doc.buttons if b["in_banner"]
        ],
        "search_forms": doc.search_forms,
    }


# ---------------------------------------------------------------------------
# 시각 고정: 매장 영업 문구는 지금 시각으로 정해진다
# ---------------------------------------------------------------------------

@contextlib.contextmanager
def frozen_now(moment):
    """매장 영업 문구가 쓰는 「지금」을 moment(시간대 없는 datetime)로 고정한다."""
    from unittest import mock

    import bakerydemo.locations.models as location_models
    from django.utils import timezone

    class FrozenDateTime(datetime.datetime):
        @classmethod
        def now(cls, tz=None):
            if tz is None:
                return moment
            return moment.replace(tzinfo=datetime.timezone.utc).astimezone(tz)

    patches = [
        mock.patch.object(timezone, "now", lambda: moment.replace(tzinfo=datetime.timezone.utc)),
    ]
    if getattr(location_models, "datetime", None) is datetime.datetime:
        patches.append(mock.patch.object(location_models, "datetime", FrozenDateTime))
    with contextlib.ExitStack() as stack:
        for p in patches:
            stack.enter_context(p)
        yield


# ---------------------------------------------------------------------------
# 원본 서버와 같은 예제 데이터
# ---------------------------------------------------------------------------

class ExampleData:
    """`load_initial_data`(원본 서버가 예제 데이터를 올리는 명령)로 테스트 DB를 채운다.

    미디어는 임시 폴더로 보낸다. 실제 DB와 bakerydemo/media/ 는 건드리지 않는다.
    """

    @classmethod
    def enable(cls):
        cls._media = tempfile.mkdtemp(prefix="bakerydemo-test-media-")
        cls._override = override_settings(MEDIA_ROOT=cls._media)
        cls._override.enable()

    @classmethod
    def load(cls):
        with contextlib.redirect_stdout(io.StringIO()):
            call_command("load_initial_data", stdout=io.StringIO(), stderr=io.StringIO())

    @classmethod
    def disable(cls):
        cls._override.disable()
        shutil.rmtree(cls._media, ignore_errors=True)


# ---------------------------------------------------------------------------
# 기대값(원본이 낸 출력) 읽기와 견주기
# ---------------------------------------------------------------------------

def dump(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=1)


def load_expected(name):
    path = EXPECTED_DIR / (name + ".json")
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def compare(case, name, actual, bugs=None):
    """기대값(원본 출력)과 지금 값을 항목마다 견준다. 다르면 항목 이름과 차이를 보여 준다."""
    bugs = bugs or {}
    expected = load_expected(name)
    if expected is None:
        case.fail(
            "기대값 파일이 없다: tests/expected/%s.json — 원본(legacy-start, .venv)이 낸 출력이 "
            "필요하다. 이 파일은 지금 값으로 새로 만들지 않는다." % name
        )
    expected.pop("_meta", None)
    keys = list(expected) + [k for k in actual if k not in expected]
    for key in keys:
        with case.subTest(항목=key):
            want = expected.get(key, "(기대값에 없음)")
            got = actual.get(key, "(지금 값에 없음)")
            if want == got:
                continue
            diff = "\n".join(
                list(
                    difflib.unified_diff(
                        dump(want).splitlines(), dump(got).splitlines(),
                        "기대값(원본 출력)", "지금 값", lineterm="", n=2,
                    )
                )[:60]
            )
            prefix = ""
            for bug_key, note in bugs.items():
                if key.startswith(bug_key):
                    prefix = "[원본 버그 유지: %s]\n" % note
                    break
            case.fail("%s항목 「%s」이(가) 원본과 다르다.\n%s" % (prefix, key, diff))
