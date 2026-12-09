"""기능마다 「지금 동작」을 글 · 순서 · 링크로 떠 내는 함수.

기대값(tests/expected/)은 이 함수를 원본(태그 legacy-start, .venv)에서 돌려 얻은 출력이고,
테스트는 같은 함수를 지금 코드에서 돌려 견준다. 함수마다 request.md 「유지할 기능」 한 줄에 해당한다.
"""
import datetime
import json
from urllib.parse import urlencode

from . import support
from .support import follow, frozen_now, header, page, parse_html, snapshot


# 원본의 버그: 고치지 않고 지킨다. 항목 이름이 이 키로 시작하면 실패 메시지에 표시한다.
BUGS = {
    "f1_menu": {
        "홈": "홈 추천 구역 1이 도움말(3개)과 달리 4개를 보인다 — templates/base/home_page.html:43, base/models.py:214",
    },
    "f2_blog": {
        "태그 링크": "태그 링크 끝에 /가 없어 한 번 이동한 뒤 열린다 — blog/models.py:118",
    },
    "f3_breads": {
        "빵 목록": "한 쪽뿐인데 쪽 이동 막대가 보이고 쪽 링크가 ?page=&page=N 꼴이다 — "
        "templates/breads/breads_index_page.html:41, templates/includes/pagination.html:19",
    },
    "f4_locations": {
        "영업 문구 · 화요일": "화요일은 늘 닫힘이다. 요일 코드가 TUES인데 비교값은 TUE다 — "
        "locations/choices.py:4, locations/models.py:188",
        "영업 문구 · 목요일": "목요일은 늘 닫힘이다. 요일 코드가 THUR인데 비교값은 THU다 — "
        "locations/choices.py:6, locations/models.py:188",
    },
    "f5_search": {
        "검색 · contact": "일반 페이지(문의·소개)는 검색되지 않는다 — search/views.py:17-35",
        "검색 · about": "일반 페이지(문의·소개)는 검색되지 않는다 — search/views.py:17-35",
        "검색 · bread": "빵 라벨만 「Bread」로 콜론이 없다 — templates/search/search_results.html:25",
    },
    "f6_contact": {},
    "f7_api": {},
    "f8_data": {},
}


def _wagtail_page_model():
    try:
        from wagtail.models import Page  # 새 판의 위치
    except ImportError:
        from wagtail.core.models import Page  # 원본의 위치
    return Page


# F1 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
def f1_menu(client):
    out = {}
    # ☰ 단추가 있다는 것까지만 본다. 단추를 눌러 메뉴가 열리는 동작은 브라우저가 필요하다.
    for label, url in (("홈", "/"), ("빵 목록", "/breads/"), ("블로그 글", "/blog/wild-yeast/"), ("문의", "/contact-us/")):
        out["머리글 · " + label] = header(client, url)
    out["홈"] = page(client, "/")
    for text, href in header(client, "/")["menu"]:
        out["메뉴 「%s」 → %s" % (text, href)] = page(client, href)
    return out


# F2 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다
def f2_blog(client):
    out = {}
    index = page(client, "/blog/")
    out["글 목록"] = index
    for text, href in index.get("links", []):
        if "/tags/" in href:
            out["태그 링크 → " + href] = follow(client, href)
    out["없는 태그"] = follow(client, "/blog/tags/no-such-tag/")
    out["글이 없는 태그(pineapple)"] = follow(client, "/blog/tags/pineapple/")
    out["태그 이름 없이 /blog/tags/"] = follow(client, "/blog/tags/")
    return out


# F3 빵: 빵마다 원산지와 종류가 보인다
def f3_breads(client):
    out = {}
    index = page(client, "/breads/")
    out["빵 목록"] = index
    for query in ("?page=1", "?page=2", "?page=abc", "?page=0"):
        out["빵 목록 " + query] = page(client, "/breads/" + query)
    for text, href in index.get("links", []):
        if href.startswith("/breads/") and href != "/breads/":
            out["빵 상세 " + href] = page(client, href)
    return out


# F4 매장: 영업시간과 영업 상태 문구가 보인다
_MOMENTS = (
    ("월요일 08:00", datetime.datetime(2026, 12, 7, 8, 0, 0)),
    ("월요일 12:00", datetime.datetime(2026, 12, 7, 12, 0, 0)),
    ("월요일 18:00", datetime.datetime(2026, 12, 7, 18, 0, 0)),
    ("월요일 18:00:01", datetime.datetime(2026, 12, 7, 18, 0, 1)),
    ("화요일 12:00", datetime.datetime(2026, 12, 8, 12, 0, 0)),
    ("수요일 12:00", datetime.datetime(2026, 12, 9, 12, 0, 0)),
    ("목요일 12:00", datetime.datetime(2026, 12, 10, 12, 0, 0)),
    ("금요일 10:00", datetime.datetime(2026, 12, 11, 10, 0, 0)),
    ("토요일 10:00", datetime.datetime(2026, 12, 12, 10, 0, 0)),
    ("일요일 10:00", datetime.datetime(2026, 12, 13, 10, 0, 0)),
)


def _open_state(main_text):
    if "currently open" in main_text and "currently closed" not in main_text:
        return "열림"
    if "currently closed" in main_text and "currently open" not in main_text:
        return "닫힘"
    return "(문구 없음)"


def f4_locations(client):
    out = {}
    index = page(client, "/locations/")
    out["매장 목록"] = index
    urls = [href for text, href in index.get("links", []) if href.startswith("/locations/") and href != "/locations/"]
    reference = dict(_MOMENTS)["월요일 12:00"]
    for url in urls:
        with frozen_now(reference):
            out["매장 상세 %s (월요일 12:00 기준)" % url] = page(client, url)
    for label, moment in _MOMENTS:
        states = {}
        with frozen_now(moment):
            for url in urls:
                states[url] = _open_state(page(client, url).get("main", ""))
        out["영업 문구 · " + label] = states
    return out


# F5 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
_QUERIES = ("bread", "yeast", "london", "chocolate", "circus", "Laugavegur", "reykjavik", "contact", "about", "xyzzy")


def f5_search(client):
    out = {}
    out["검색창"] = header(client, "/")["search_forms"]
    for q in _QUERIES:
        out["검색 · " + q] = page(client, "/search/?" + urlencode({"q": q}))
    for extra in ("&page=2", "&page=3", "&page=abc", "&page=99"):
        out["검색 · bread" + extra] = page(client, "/search/?q=bread" + extra)
    out["검색어 없음(주소에 q 없음)"] = page(client, "/search/")
    out["검색어 없음(q가 비어 있음)"] = page(client, "/search/?q=")
    return out


# F6 문의: 문의를 보내면 감사 화면이 뜬다
def f6_contact(client):
    from django.core import mail

    try:
        from wagtail.contrib.forms.models import FormSubmission
    except ImportError:  # pragma: no cover
        from wagtail.contrib.forms.models import FormSubmission

    out = {}
    url = "/contact-us/"
    out["양식"] = page(client, url)

    before = FormSubmission.objects.count()
    mail.outbox.clear()
    data = {
        "subject": "테스트 제목",
        "your_name": "홍길동",
        "your_email": "hong@example.com",
        "purpose": "Feedback",
        "body": "테스트 문의입니다.",
    }
    out["정상 제출 → 감사 화면"] = snapshot(client.post(url, data))
    saved = FormSubmission.objects.order_by("-id").first()
    form_data = saved.form_data if saved else None
    if isinstance(form_data, str):
        form_data = json.loads(form_data)
    out["정상 제출 뒤 저장과 메일"] = {
        "저장된 제출 수 증가": FormSubmission.objects.count() - before,
        "저장된 내용": form_data,
        "보낸 메일": [
            {"제목": m.subject, "보낸이": m.from_email, "받는이": list(m.to), "본문": m.body}
            for m in mail.outbox
        ],
    }

    before = FormSubmission.objects.count()
    mail.outbox.clear()
    out["필수값 빠짐 → 오류 화면"] = snapshot(client.post(url, {"your_name": "홍길동"}))
    out["필수값 빠짐 뒤 저장과 메일"] = {
        "저장된 제출 수 증가": FormSubmission.objects.count() - before,
        "보낸 메일 수": len(mail.outbox),
    }
    return out


# F7 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다
_API = (
    ("pages 목록", "/api/v2/pages/"),
    ("pages 목록 limit=5&offset=5", "/api/v2/pages/?limit=5&offset=5"),
    ("pages 빵만(type=breads.BreadPage)", "/api/v2/pages/?type=breads.BreadPage"),
    ("pages 블로그 최신순", "/api/v2/pages/?type=blog.BlogPage&order=-first_published_at"),
    ("pages slug=wild-yeast", "/api/v2/pages/?slug=wild-yeast"),
    ("pages search=yeast", "/api/v2/pages/?search=yeast"),
    ("pages child_of=3", "/api/v2/pages/?child_of=3"),
    ("pages 상세 60(홈)", "/api/v2/pages/60/"),
    ("pages 상세 62(블로그 글)", "/api/v2/pages/62/"),
    ("pages 상세 34(빵)", "/api/v2/pages/34/"),
    ("pages 없는 번호", "/api/v2/pages/9999/"),
    ("pages 잘못된 type", "/api/v2/pages/?type=nope.Nope"),
    ("images 목록", "/api/v2/images/"),
    ("images 상세 9", "/api/v2/images/9/"),
    ("documents 목록", "/api/v2/documents/"),
)


def f7_api(client):
    out = {}
    for label, url in _API:
        response = client.get(url)
        content_type = response.get("Content-Type", "").split(";")[0]
        try:
            body = json.loads(response.content.decode("utf-8"))
        except ValueError:
            body = response.content.decode("utf-8")
        out[label] = {"status": response.status_code, "content_type": content_type, "body": body}
    return out


# F8 데이터: DB의 페이지와 이미지가 그대로다
def f8_data(client):
    from wagtail.images.models import Image

    Page = _wagtail_page_model()
    out = {}
    rows = Page.objects.order_by("path").values_list(
        "path", "depth", "url_path", "slug", "title",
        "content_type__app_label", "content_type__model", "live", "show_in_menus",
    )
    out["페이지 트리"] = [list(r) for r in rows]
    out["이미지"] = [
        [i.id, i.title, i.file.name, i.width, i.height, i.collection.name]
        for i in Image.objects.select_related("collection").order_by("id")
    ]
    out["갤러리 화면"] = page(client, "/gallery/")
    doc = parse_html(client.get("/").content.decode("utf-8"))
    out["푸터 글"] = " ".join("".join(doc.text.get("footer", [])).split())
    return out


FEATURES = {
    "f1_menu": f1_menu,
    "f2_blog": f2_blog,
    "f3_breads": f3_breads,
    "f4_locations": f4_locations,
    "f5_search": f5_search,
    "f6_contact": f6_contact,
    "f7_api": f7_api,
    "f8_data": f8_data,
}
