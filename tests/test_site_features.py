"""기능 중심 테스트 — 업그레이드 전에 「지금 동작」을 지킨다.

기대값은 2022년 원본(태그 legacy-start, .venv)이 실제로 낸 출력이다(tests/expected/).
옳은 동작이 아니라 지금 동작을 지키므로, 원본의 버그도 그대로 지킨다. 실패 메시지에
「[원본 버그 유지: …]」가 붙은 항목이 그것이다.

테스트 DB에는 원본 서버와 같은 예제 데이터를 넣는다(`load_initial_data`).
시각에 따라 바뀌는 값(매장 영업 문구)은 시각을 고정한다.
"""
from django.test import TestCase

from . import snapshots, support


class SiteFeatureTests(TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        support.ExampleData.enable()
        try:
            super().setUpClass()
        except Exception:
            support.ExampleData.disable()
            raise

    @classmethod
    def setUpTestData(cls):
        support.ExampleData.load()

    @classmethod
    def tearDownClass(cls):
        try:
            super().tearDownClass()
        finally:
            support.ExampleData.disable()

    def check(self, name):
        actual = snapshots.FEATURES[name](self.client)
        support.compare(self, name, actual, snapshots.BUGS[name])

    # 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
    def test_f1_menu(self):
        self.check("f1_menu")

    # 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다
    def test_f2_blog(self):
        self.check("f2_blog")

    # 빵: 빵마다 원산지와 종류가 보인다
    def test_f3_breads(self):
        self.check("f3_breads")

    # 매장: 영업시간과 영업 상태 문구가 보인다
    def test_f4_locations(self):
        self.check("f4_locations")

    # 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
    def test_f5_search(self):
        self.check("f5_search")

    # 문의: 문의를 보내면 감사 화면이 뜬다
    def test_f6_contact(self):
        self.check("f6_contact")

    # 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다
    def test_f7_api(self):
        self.check("f7_api")

    # 데이터: DB의 페이지와 이미지가 그대로다
    def test_f8_data(self):
        self.check("f8_data")
