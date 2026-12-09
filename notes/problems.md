# 문제 기록 (초안)

Wagtail 8.1 · Django 6 · Python 3.12 업그레이드의 문제 기록 초안이다. 무엇을 올릴지는 고르는 사람이 정한다.

- 출처: `notes/gap.md`(차이 분석), `notes/request.md`(유지할 기능 8개), `notes/keep.md`(체크리스트 누락 점검 요청문).
- 이 파일은 코드를 고치지 않았고, 아래 확인 방법도 제가 실행해 보지 않은 **예시**다. 명령은 `.venv`가 아니라 새로 만들 3.12 환경 기준으로 읽어야 하는 것이 많다.
- 문제로 올린 기준: ① 올리기를 막는 줄(`막음`), ② `request.md`의 유지 기능을 깨뜨릴 수 있는 줄(`위험`). 나머지는 맨 아래 「올리지 않은 줄」에 이유와 함께 모았다.
- 근거 표기는 gap.md와 같다: **확인**(파일·명령으로 직접 봄) / **문서**(하위 에이전트가 공식 문서·PyPI를 읽고 인용) / **추측**(직접 확인하지 못함).
- `gap.md`의 번호(P·C·T·F·D)는 그 표의 줄 번호다.

## 요약: 올릴 문제 고르기

| ID | 문제 | 종류 | 영향 기능 | gap 줄 | 얽힘 | 올릴까 |
|---|---|---|---|---|---|---|
| PR-01 | Python 런타임이 3.9/3.10 | 막음 | 전체 | P1 | PR-02 | [ ] |
| PR-02 | Django·Wagtail 핀과 하위 의존성 범위 불일치 | 막음 | 전체 | P2~P7 | PR-01, PR-03 | [ ] |
| PR-03 | 기동에 필요한 보조 패키지(debug-toolbar, dotenv) | 위험 | 전체(기동) | P9, P10 | PR-02 | [ ] |
| PR-04 | 구식 임포트 경로·패널 클래스 | 막음 | 전체(기동) | C1, C3 | **PR-05, PR-06, PR-07** | [ ] |
| PR-05 | 마이그레이션 이력과 StreamField 변환, 기존 DB 보존 | 막음 | 블로그·빵·매장·홈·데이터 | C2, D2 | **PR-04**, PR-09 | [ ] |
| PR-06 | `modeladmin` 제거 | 막음 | (기동; 방문자 화면 무관) | C4 | **PR-04**, PR-02 | [ ] |
| PR-07 | 검색 코드 경로(Query 이동·INDEX 옵션·색인) | 막음 | 검색 | C5, C6, C7, D4 | **PR-04**, PR-08, PR-09 | [ ] |
| PR-08 | 운영 Elasticsearch(5.5.3) 백엔드 | 막음(운영) | 검색 | P11 | PR-07 | [ ] |
| PR-09 | 시드 데이터 로드(`locale` 없음, 검색 기록 모델) | 막음(시드) | 데이터 | D1, D3 | PR-05, PR-07 | [ ] |
| PR-10 | 외부 API 응답이 같은지 | 위험 | API | C13 | PR-02 | [ ] |
| PR-11 | 문의 폼 저장·감사 화면·메일 | 위험 | 문의 | C9 | PR-04, PR-05 | [ ] |
| PR-12 | 페이지 컨텍스트와 템플릿 `self` | 위험 | 메뉴·블로그·빵·매장 | C10, T1 | PR-04 | [ ] |
| PR-13 | 아이콘 패키지 `wagtailfontawesome` | 위험 | 전 화면(푸터) | P8, F2 | PR-02 | [ ] |
| PR-14 | 운영 배포 의존성·저장소 설정 | 위험(운영) | 이미지·정적 파일 | P12, C11 | PR-01, PR-02 | [ ] |

## 얽힌 묶음 (함께 풀어야 하는 것)

- **A. 환경 선결**: PR-01 + PR-02 (+ PR-03). 파이썬과 패키지 판이 정해져야 나머지를 실행해서 확인할 수 있다.
- **B. 기동 불가 묶음**: PR-04 + PR-05 + PR-06. 임포트 경로(`wagtail.core`)가 코드·마이그레이션 양쪽에 있고, 패널 클래스와 `modeladmin`이 같은 모델·`INSTALLED_APPS`를 건드린다. 하나만 고쳐서는 `manage.py check`나 `migrate`가 통과하지 않는다.
- **C. 검색 묶음**: PR-04(`search/views.py`의 임포트) + PR-07 + PR-08 + PR-09(시드의 `wagtailsearch.query`). 같은 `Query` 모델과 `WAGTAILSEARCH_BACKENDS`를 서로 다른 곳에서 쓴다.
- **D. 데이터 묶음**: PR-05(기존 DB 변환) + PR-09(시드). 같은 StreamField·`locale` 변경을 기존 DB 경로와 시드 경로에서 각각 겪는다.

---

## PR-01. Python 런타임이 3.9/3.10

- **막는 이유**: wagtail 8.1은 Python `>=3.11`(PyPI `requires_python`), Django 6.0은 3.12~3.14. 현재 런타임·가상환경은 3.9·3.10이다.
- **근거**: `runtime.txt`(`python-3.10.2`), `Dockerfile:1`(`python:3.9-slim`)·`:33`(`python3.9 -m venv`), `.venv/pyvenv.cfg`(3.10). **확인**. PyPI wagtail 8.1.1·Django FAQ 표: **문서**.
- **참고**: 이 PC의 `py -0`에는 3.13만 있다. `py -3.12`는 실행되지 않았다(`setup/kit.json`의 `python_new`는 3.12.16).
- **완료 상태**: 새 가상환경의 Python이 3.12.x이고, `runtime.txt`와 `Dockerfile`의 파이썬 판도 3.12 계열이다.
- **확인 방법(예시)**: 새 환경의 `python -V`가 3.12.x인지 본다. `runtime.txt`·`Dockerfile`의 문자열을 눈으로 확인한다.
- **얽힘**: PR-02. 패키지 판은 파이썬 판에 따라 달라진다.

## PR-02. Django·Wagtail 핀과 하위 의존성 범위 불일치

- **막는 이유**: 핀이 8.1 요구와 정면으로 어긋난다.
  - `requirements/base.txt:1` Django `>=4.0,<4.1`(설치 4.0.10) ← wagtail 8.1은 `Django>=5.2`
  - `base.txt:3` wagtail `>=2.16,<2.17`(설치 2.16.3) ← 8.1.x(최신 8.1.1, 2026-12-07)
  - 하위: django-modelcluster `>=6.5,<7`(설치 5.3), django-taggit `>=5.0,<7`(2.1.0), django-treebeard `>=4.8,<6.0`(4.7.1), djangorestframework `>=3.18.0,<4`(3.15.1), django-filter `>=23.3`(21.1), draftjs_exporter `>=7.3.0,<8`(2.1.7), beautifulsoup4 `>=4.13.3,<5`(4.9.3), Willow[heif] `>=1.11.0,<2`(1.4.1)
- **근거**: 설치 판은 pip list(**확인**), 요구 범위는 PyPI `requires_dist`(**문서**). 공식 안내는 "한 feature 릴리스씩 올리라"는 것이다(**문서**).
- **함께 있는 위험**
  - treebeard: 요구는 `<6.0`인데 PyPI 최신은 7.0.3. Django 6.0에서 동작하는 4.8~5.x가 있는지 모른다. **추측**
  - Pillow 9.5.0의 3.12 바이너리 여부. **추측**
  - 새로 딸려 오는 django-ninja, pydantic, django-permissionedforms, laces, django-tasks, modelsearch, swapper가 설정을 요구하는지. **추측**
- **완료 상태**: 의존성이 충돌 없이 풀리고, 새 환경에서 `django`가 6.0.x, `wagtail`이 8.1.x이며 `pip check`가 통과한다.
- **확인 방법(예시)**: `py -3.12 ..\setup\kituv.py pip list -p <새 환경>`으로 판을 보고, `pip check`를 같은 방식으로 돌린다.
- **얽힘**: PR-01, PR-03. (한 번에 8.1로 건너뛸지 단계별로 올릴지는 고르는 사람이 정한다.)

## PR-03. 기동에 필요한 보조 패키지

- **위험**: 코드가 아래 패키지를 무조건 불러서, 호환되지 않으면 서버가 뜨지 않는다.
  - django-debug-toolbar `>=3.2,<4`(`base.txt:5`) → 최신 9.0.0(`django>=5.2`). `urls.py:5,24`가 조건 없이 임포트하고 `settings/base.py:66,78`에서 앱·미들웨어로 등록한다. **확인+문서**
  - django-dotenv==1.4.1(`base.txt:2`, 최신 1.4.2·2017): Django 6·Py3.12 지원 명시 없음. `wsgi.py`가 `dotenv.read_dotenv`를 호출한다. **확인+추측**
- **완료 상태**: `manage.py check`가 통과하고 개발 서버가 뜬다. `wsgi` 모듈이 오류 없이 임포트된다.
- **확인 방법(예시)**: 새 환경에서 `manage.py check`, 개발 서버 기동, `python -c "import bakerydemo.wsgi"`.
- **얽힘**: PR-02.

## PR-04. 구식 임포트 경로·패널 클래스

- **막는 이유**: 5.0에서 `wagtail.core`, `wagtail.admin.edit_handlers`와 `StreamFieldPanel`·`ImageChooserPanel`·`SnippetChooserPanel`이 제거됐다. 3.0 노트가 `wagtail updatemodulepaths`를 안내한다. `PageChooserPanel`은 `page_type` 등을 안 쓰면 `FieldPanel`로 대체된다. **문서**
- **근거(전부 확인)**
  - `wagtail.core`: `urls.py:9`, `base/models.py:16-17`, `base/blocks.py:3`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`, `settings/base.py:60`
  - 패널: `base/models.py:8,19`, `blog/models.py:13,16,18`, `breads/models.py:7,14`, `locations/models.py:10,13`
- **완료 상태**: 위 파일들에 `wagtail.core`·`edit_handlers` 임포트가 없고, `manage.py check`가 `ImportError` 없이 통과한다.
- **확인 방법(예시)**: 저장소에서 `wagtail.core`, `edit_handlers`를 검색해 0건인지 본다. 새 환경에서 `manage.py check`.
- **얽힘**: **PR-05**(마이그레이션이 같은 `wagtail.core`를 임포트), **PR-06**(같은 `INSTALLED_APPS`·모델), **PR-07**(`search/views.py`).

## PR-05. 마이그레이션 이력과 StreamField 변환, 기존 DB 보존

- **막는 이유**
  - 마이그레이션 파일이 `wagtail.core.blocks/fields`를 직접 임포트한다. 로드 단계에서 실패할 것으로 본다(실패 양상은 **추측**): `base/migrations/0001:8-9`·`0002`, `blog/migrations/0001:10-11`·`0003`, `breads/migrations/0001:8-9`·`0003`, `locations/migrations/0001:9-10`·`0003`. **확인**
  - StreamField 컬럼 8개의 JSON 변환: 프로젝트 마이그레이션에 `use_json_field`가 없다. 5.0은 "새 정의에는 필수(5.0 이전 마이그레이션은 예외)", 6.0은 "인수 불필요"다. 컬럼 위치: `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`. **확인+문서**. 현재 DB 컬럼이 텍스트인지는 `bakerydemodb`를 열지 않아 **추측**.
  - `.travis.yml:24`가 `makemigrations --check`를 돌린다. **확인**
- **유지 기능과의 관계**: 체크리스트의 "DB의 페이지와 이미지가 그대로"가 여기서 깨질 수 있다.
- **완료 상태**: 복사본 DB에 `migrate`가 오류 없이 끝나고, `makemigrations --check`가 변경 없음으로 나오며, 이전과 같은 페이지·이미지가 같은 본문으로 보인다.
- **확인 방법(예시)**: 업그레이드 전에 `bakerydemodb` 복사본과 페이지 수·본문 몇 개를 적어 둔다. 업그레이드 뒤 복사본에서 `migrate`를 돌리고 같은 페이지를 연다. 이미 있는 DB는 현재 `.venv`로도 열 수 있다.
- **얽힘**: **PR-04**와 같이 풀어야 한다(같은 임포트). PR-09(시드 경로)와 짝이다.

## PR-06. `modeladmin` 제거

- **막는 이유**: `wagtail.contrib.modeladmin`이 6.0에서 제거됐다. 대체는 `wagtail-modeladmin` 2.5.0(`Wagtail>=7.0`, Django 6.0 명시). **문서**
- **근거**: `settings/base.py:57`, `base/wagtail_hooks.py:1-2,71-72`. **확인**
- **유지 기능과의 관계**: 방문자 화면과 무관하다. 다만 `INSTALLED_APPS`에 남아 있으면 기동이 막힌다.
- **완료 상태**: 앱이 뜨고, 관리자 화면에 "Bread Categories"·"Bakery Misc" 메뉴(원산지·종류·재료·사람·푸터)가 그대로 있다. (대체 방식은 고르는 사람이 정한다.)
- **확인 방법(예시)**: 관리자에 로그인해 두 메뉴가 있는지, 항목을 열 수 있는지 본다.
- **얽힘**: **PR-04**와 같은 `INSTALLED_APPS`·모델 패널을 건드린다. PR-02(`Wagtail>=7.0` 요건).

## PR-07. 검색 코드 경로

- **막는 이유**
  - `from wagtail.search.models import Query`는 5.0에서 `wagtail.contrib.search_promotions.models`로 안내됐고 6.0에서 `wagtail.search`를 완전히 떠났다. `search/views.py:6,38-41`. **확인+문서**
  - `WAGTAILSEARCH_BACKENDS`의 `INDEX` 옵션이 7.2에서 deprecated, 8.0에서 제거됐다. `settings/base.py:179-183`. 노트는 ES/OpenSearch를 말하고 DB 백엔드에도 해당하는지는 **추측**.
- **함께 있는 위험**
  - 검색이 7.2부터 modelsearch로 바뀌었다. `INSTALLED_APPS`의 `wagtail.search`(`base.py:53`)와 백엔드 경로가 그대로인지는 **추측**. 7.2는 `update_index` 재실행을 권한다(색인 테이블 변화는 **추측**).
  - 검색 화면이 모델 3개를 하드코딩하고 결과 라벨도 모델명에 묶여 있다. `search/views.py:17-35`, `search_results.html:20-22`. **확인**
- **유지 기능과의 관계**: "검색하면 맞는 글·빵·매장이 나온다".
- **완료 상태**: `/search/?q=`가 오류 없이 열리고, 업그레이드 전에 적어 둔 검색어의 결과(블로그 글·빵·매장)가 같은 라벨("Blog post:", "Location:", "Bread")로 나온다. 검색어 없음·결과 없음 문구도 그대로다.
- **확인 방법(예시)**: 현재 서버에서 블로그·빵·매장 제목 일부로 검색해 결과 목록을 적어 둔다. 업그레이드 뒤 같은 검색어로 비교한다. 빈 검색어, 없는 검색어도 본다.
- **얽힘**: **PR-04**(같은 파일의 임포트), PR-08, PR-09.

## PR-08. 운영 Elasticsearch(5.5.3) 백엔드

- **막는 이유**: ES 5·6 백엔드가 6.0에서 제거됐다. 7.2부터는 ES 9/OpenSearch이고 modelsearch가 검색을 맡는다. **문서**
- **근거**: `requirements/production.txt:2`(`elasticsearch==5.5.3`), `settings/production.py:51,54,62`, `search/views.py:17`(분기). **확인**
- **결정 필요**: 운영이 ES를 쓰는지 모른다. 안 쓰면 이 문제는 삭제 대상이다.
- **완료 상태**: (쓰는 경우) 운영 설정이 지원되는 ES/OpenSearch 판을 가리키고, 검색 결과가 PR-07의 기준과 같다. (안 쓰는 경우) `production.py`의 ES 블록이 정리됐다는 결정이 기록돼 있다.
- **확인 방법(예시)**: 운영 환경 변수 `ELASTICSEARCH_ENDPOINT` 설정 여부를 확인한다. 설정돼 있으면 같은 검색어로 결과를 비교한다.
- **얽힘**: PR-07.

## PR-09. 시드 데이터 로드

- **막는 이유**
  - 시드 `bakerydemo/base/fixtures/bakerydemo.json`에 `locale` 항목이 없다(페이지 31개 모두, `wagtailcore.locale` 레코드도 없음). 7.3은 "fixture는 `locale_id`를 명시해야 한다"고 한다. 실패 양상은 **추측**. **확인+문서**
  - 같은 시드에 `wagtailsearch.query` 3건·`querydailyhits` 3건이 있다. `Query`가 6.0에서 `wagtail.search`를 떠났으므로 모델 라벨이 달라지면 `loaddata`가 실패할 수 있다. **확인+추측**
- **근거**: `load_initial_data.py:41`(`loaddata`)·`:42`(`update_index`), `app.json`의 postdeploy. 시드 규모(확인): 페이지 31, 이미지 37, 빵 11, 블로그 6, 매장 6, 문의 폼 1·제출 1.
- **완료 상태**: 빈 DB에 `migrate` 후 `load_initial_data`가 끝까지 돌고, 위 개수가 같고 홈이 열린다.
- **확인 방법(예시)**: 새 빈 DB(복사본 아님)로 `load_initial_data`를 돌려 오류가 없는지, 관리자에서 페이지·이미지 수를 센다.
- **얽힘**: PR-05(기존 DB 경로의 짝), PR-07(`Query`).

## PR-10. 외부 API 응답이 같은지

- **위험**: `/api/v2/pages/`·`/images/`·`/documents/`를 `api.py:1-18`에서 그대로 등록한다. 모델에 `api_fields`가 없어 응답이 Wagtail 기본 필드에만 의존한다. 8.1은 "v2 API는 변경 없이 유지"라고 하나 응답 동일성은 노트로 확정할 수 없다. **확인+문서; 동일성은 추측**
- **유지 기능과의 관계**: "`/api/v2/pages/` 응답의 항목 이름과 값이 그대로다".
- **완료 상태**: 업그레이드 전후에 저장한 응답이 항목 이름과 값이 같다(JSON diff가 비어 있음). 항목 이름이 늘거나 값이 바뀌었다면 그 차이를 알고 받아들였다고 기록돼 있다.
- **확인 방법(예시)**: 현재 서버에서 `/api/v2/pages/`, `/api/v2/images/`, `/api/v2/documents/`와 `?type=breads.BreadPage`, 상세 `/api/v2/pages/<id>/`를 파일로 저장한다. 업그레이드 뒤 같은 주소를 받아 비교한다.
- **참고(이 문제의 범위 밖)**: 8.2부터 v2 API는 deprecation 경고, 9.0에서 제거 예정이다. **문서**
- **얽힘**: PR-02(DRF 3.18·django-ninja 등). PR-05·PR-09(데이터가 같아야 값이 같다).

## PR-11. 문의 폼 저장·감사 화면·메일

- **위험**: `FormPage`/`FormField`는 `AbstractEmailForm`을 쓴다(`base/models.py:331-365`). 관련 변경은 3.0 `clean_name` 정리·`form_data` JSON 변환, 6.1 제출 목록의 `ordering`→`default_ordering`(커스텀 뷰에만)이다. `clean_name` 마이그레이션은 이미 있다(`base/migrations/0005_formfield_clean_name.py`). **확인+문서; 직접 영향은 추측**
- **유지 기능과의 관계**: "문의를 보내면 감사 화면이 뜬다". 보낸 문의가 관리자 제출 목록에 남고 메일 발송이 호출되어야 한다.
- **완료 상태**: 문의 페이지에서 폼을 제출하면 감사 화면이 뜨고, 관리자에 제출이 하나 늘며, 개발 설정(콘솔 메일 백엔드, `settings/dev.py`)에서 메일 내용이 콘솔에 찍힌다. 필수값 누락 시 오류 표시와 CSRF도 그대로다.
- **확인 방법(예시)**: 문의 페이지에서 정상 제출·필수값 누락 제출을 해 보고, 관리자의 제출 목록과 서버 콘솔을 본다.
- **얽힘**: PR-04, PR-05(같은 모델 파일·마이그레이션).

## PR-12. 페이지 컨텍스트와 템플릿 `self`

- **위험**
  - 템플릿이 `self`를 곳곳에서 쓴다: `includes/head.html:16-23`(`seo_title`·`title`·`search_description`), `base.html:7`, `blog/blog_page.html:6`, `base/gallery_page.html:5`, `blocks/*.html`. 8.0·8.1 노트에 제거 언급이 없고, 3.0~7.3 노트를 훑은 에이전트도 찾지 못했다. 동작은 **추측**. **확인**
  - `get_context(self, request)` 오버라이드: `blog/models.py:170`, `breads/models.py:208`, `locations/models.py:114,201`. 시그니처 변경은 노트에서 찾지 못했다. **확인; 영향은 추측**
- **유지 기능과의 관계**: 메뉴(모든 화면 도달), 블로그(글 목록 순서·태그), 빵(원산지·종류), 매장(영업시간·상태 문구).
- **완료 상태**: 홈·블로그 목록·블로그 글·빵 목록·빵 상세·매장 목록·매장 상세에서 `<title>`·메타 설명·본문 블록이 이전과 같고, 아래가 그대로다.
  - 블로그 글 목록의 순서가 같고, 태그를 누르면 그 태그의 글만 남는다. 없는 태그는 목록으로 돌아가며 안내가 뜬다.
  - 빵 카드·상세에 원산지(Origin)·종류(Type)가 보이고 한 쪽 12개 페이징이 같다.
  - 매장에 영업시간과 "currently open / Sorry, this location is currently closed" 문구가 보인다.
  - 좁은 화면에서 ☰ 단추로 메뉴가 열린다.
- **확인 방법(예시)**: 현재 서버에서 위 화면들의 페이지 소스(또는 화면)를 저장해 두고 업그레이드 뒤와 비교한다.
- **얽힘**: PR-04(기동). PR-14(정적 파일이 안 나오면 ☰가 같이 깨진다).

## PR-13. 아이콘 패키지 `wagtailfontawesome`

- **위험**: `base.txt:4`가 `>=1.1.3,<1.2`로 묶는다. 최신 1.2.1(2020)은 `wagtail>=1.4.0`·`Django>=1.7.1`이라 상한은 없지만 Django 6·Py3.12 지원 명시가 없다. 대체 패키지(`-v6`, `wagtail-font-awesome`)는 PyPI에 없다. `templates/includes/head.html:30-31`이 `{% load wagtailfontawesome %}`와 `fontawesome_css`를 쓰고 `includes/footer.html:9-18`이 아이콘을 쓴다. `settings/base.py:65`가 앱으로 등록한다. **확인+문서+추측**
- **유지 기능과의 관계**: 모든 화면의 `<head>`를 만드는 템플릿이라 깨지면 전 화면이 영향을 받는다.
- **완료 상태**: 어느 화면을 열어도 오류가 없고 푸터 아이콘이 이전과 같이 보인다.
- **확인 방법(예시)**: 홈과 다른 화면의 푸터를 눈으로 비교한다. 개발자 도구에서 CSS 404가 없는지 본다.
- **얽힘**: PR-02.

## PR-14. 운영 배포 의존성·저장소 설정

- **위험(운영)**
  - 낡은 핀: `production.txt` dj-database-url==0.4.1(`:4`), uwsgi `<2.1`(`:5`), whitenoise `<5.1`(`:7`), boto3==1.9.189(`:8`), google-cloud-storage==1.20.0(`:9`), django-storages `<1.9`(`:10`), botocore `<1.13`(`:12`), aws-requests-auth(`:13`), django-redis==5.2.0(`:14`), django_cache_url==2.0.0(`:15`). 최신판에서 Django 6.0을 명시한 것: whitenoise 6.12.0, django-redis 7.0.0, django-cache-url 3.4.6. 명시가 없는 것: django-storages 1.14.6, uwsgi 2.0.31. **확인+문서**
  - Django 5.1에서 `DEFAULT_FILE_STORAGE`·`STATICFILES_STORAGE`가 제거돼 설정이 조용히 무시된다: `settings/production.py:92,101,110`. 업로드가 S3/GCS 대신 로컬로, 정적 파일이 해시 없이 처리될 수 있다. **확인+문서**
- **유지 기능과의 관계**: 체크리스트의 이미지 보존, ☰ 메뉴(JS·CSS가 나와야 함).
- **결정 필요**: 운영이 S3/GCS/Redis를 실제로 쓰는지 모른다.
- **완료 상태**: 운영 설정으로 정적 파일 수집(`Dockerfile:60` `collectstatic`)이 성공하고, 미디어가 의도한 저장소에 쌓이며, 사이트 이미지와 CSS·JS가 나온다.
- **확인 방법(예시)**: 운영과 같은 설정으로 `collectstatic`을 돌려 보고, 이미지를 올려 저장 위치를 확인한다. 사용 중인 저장소·캐시를 먼저 확인한다.
- **얽힘**: PR-01, PR-02.

---

## 올리지 않은 줄

| gap 줄 | 이유 |
|---|---|
| P13 | 정보 줄이다. Django 6.0(3.12 이상)과 wagtail 8.1(3.11~3.15)이 3.12에서 겹친다는 사실이라 막는 것이 없다. |
| C8 | `classname="full"`(4.0 제거)·`col6`은 관리자 편집 화면에만 영향을 준다. 막지도, 유지 기능을 깨지도 않는다(`col6`은 추측). PR-04에서 모델 파일을 고칠 때 같이 보게 된다. |
| C12 | `USE_L10N`은 무시될 뿐이고, `DEFAULT_AUTO_FIELD`는 `AutoField`로 명시돼 6.0 기본값 변경을 받지 않는다. 프로젝트 코드에 `length_is`·`ifequal`·`ugettext`·`pytz`·`index_together`·`api_fields` 사용도 없다(검색 0건). |
| C14 | 사이트맵·리다이렉트 변화(8.1)는 `request.md` 유지 기능에 없다. 체크리스트에 넣을지는 `keep.md`의 누락 점검 결과로 정한다. 넣기로 하면 문제로 올린다. |
| C15 | `is_open()`이 시간대 없는 `datetime.now()`를 쓰는 것은 기존 동작이고 업그레이드가 바꾸지 않는다(추측). 매장 영업 문구는 PR-12의 완료 상태에서 확인한다. |
| T2 | 렌디션 화질(7.3)·AVIF/WebP 변환(8.0)은 유지 기능에 없는 화질 차이다. |
| T3 | 리치텍스트 출력(6.1)의 미세한 HTML 차이는 추측이고, 있다면 PR-12의 화면 비교에서 드러난다. |
| T4 | `{% wagtailuserbar %}`(4.2 웹 컴포넌트)는 로그인한 편집자에게만 보여 방문자 기능과 무관하다. |
| F1 | ☰·드롭다운이 의존하는 jQuery 1.12.4 + Bootstrap 3은 업그레이드가 건드리지 않는다. ☰ 동작은 PR-12(화면)와 PR-14(정적 파일)에서 확인한다. |
| F3 | Google 지도(소스의 하드코딩된 키)는 외부 서비스이고 업그레이드와 무관하다. |
| D5 | 개발 DB(SQLite)·PostgreSQL 판 요건은 환경 추측이고, `docker-compose.yml`의 PostgreSQL 판은 확인하지 못했다. 확인해서 어긋나면 그때 문제로 올린다. |

## 이 초안에서 확인하지 못한 것

- 앱 실행, 의존성 해석, `bakerydemodb` 열람은 하지 않았다. 완료 상태 중 "~일 것"은 문서와 코드 읽기에서 나온 기대다.
- 8.0·8.1·3.0~7.3 노트와 PyPI 내용은 하위 에이전트가 읽은 것이고 제가 다시 열어 보지 않았다.
- 운영 환경(ES·S3/GCS·Redis·PostgreSQL 판)은 모른다. PR-08·PR-14에 결정이 필요하다고 적었다.
