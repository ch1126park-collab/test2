# bakerydemo 업그레이드 장애물·위험 (Wagtail 8.1 · Django 6 · Python 3.12)

작성일: 2026-12-09. 설치·수정 없이 읽기만 했다.

구분 읽는 법
- **확인**: 이 저장소의 파일이나 명령 출력을 직접 본 것.
- **문서**: 하위 에이전트가 공식 문서와 PyPI 메타데이터를 읽고 인용한 것. 같은 페이지를 다시 열어 보지는 않았다.
- **추측**: 직접 확인하지 못한 것.

## 먼저 알려 둘 것
- `py -3.12 ..\setup\kituv.py pip list -p .venv`는 이 PC에서 실행되지 않았다. `py` 런처가 3.13만 찾는다(`py -0`). 그래서 `py -3.13`으로 같은 스크립트를 돌렸다.
- 설치된 판은 `setup/lock-2022.txt`의 38개와 같다: django 4.0.10, wagtail 2.16.3, pillow 9.5.0, djangorestframework 3.15.1, django-modelcluster 5.3, django-taggit 2.1.0, django-treebeard 4.7.1, django-filter 21.1, willow 1.4.1 등. `pip check`는 통과했다.
- `.venv`는 Python 3.10이다(`.venv/pyvenv.cfg`). 덮어 올릴 수 없고 3.12로 새로 만들어야 한다.
- `notes/keep.md`는 체크리스트가 아니라 "체크리스트에 빠진 기능을 찾아 달라"는 요청문이다. 그래서 "내 체크리스트"는 `notes/request.md`의 유지 기능 8개(메뉴·블로그·빵·매장·검색·문의·API·데이터)로 보았다.
- 앱을 실행하거나 의존성을 풀어 보지 않았고, `bakerydemodb` 파일은 열지 않았다.

## 표

| 분류 | # | 막음/위험 | 내용 (요구 범위 → 현재) | 근거 | 구분 | 영향 기능 |
|---|---|---|---|---|---|---|
| 패키지 | P1 | **막음** | Python: wagtail 8.1은 `>=3.11`, Django 6.0은 3.12~3.14. 현재 런타임은 3.10·3.9, venv도 3.10 | `runtime.txt`(3.10.2), `Dockerfile:1,33`(3.9), `.venv/pyvenv.cfg`(3.10), PyPI wagtail 8.1.1 `requires_python>=3.11`, Django FAQ 표 | 확인+문서 | 전체 |
| 패키지 | P2 | **막음** | Django: wagtail 8.1은 `Django>=5.2`. 현재 `>=4.0,<4.1`, 설치 4.0.10 | `requirements/base.txt:1`, pip list, PyPI wagtail `requires_dist` | 확인+문서 | 전체 |
| 패키지 | P3 | **막음** | wagtail `>=2.16,<2.17` → 8.1(최신 8.1.1, 2026-12-07). 공식 안내는 "한 feature 릴리스씩 올리라"이고, 2.16→8.1은 사이에 3.0·4.x·5.x·6.x·7.x가 있다 | `base.txt:3`, 업그레이드 가이드 | 확인+문서 | 전체 |
| 패키지 | P4 | **막음** | wagtail 8.1이 요구하는 하위 패키지의 범위와 현재 설치 판:<br>• django-modelcluster `>=6.5,<7` ← 5.3<br>• django-taggit `>=5.0,<7` ← 2.1.0<br>• django-treebeard `>=4.8,<6.0` ← 4.7.1<br>• djangorestframework `>=3.18.0,<4` ← 3.15.1<br>• django-filter `>=23.3` ← 21.1<br>• draftjs_exporter `>=7.3.0,<8` ← 2.1.7<br>• beautifulsoup4 `>=4.13.3,<5` ← 4.9.3<br>• Willow[heif] `>=1.11.0,<2` ← 1.4.1 | pip list(확인), PyPI wagtail 8.1.1 `requires_dist` | 확인+문서 | 전체 |
| 패키지 | P5 | 위험 | treebeard: wagtail은 `<6.0`을 요구하는데 PyPI 최신은 7.0.3(`django>=5.2`)이다. Django 6.0에서 동작하는 4.8~5.x 판이 있는지 확인하지 못했다 | PyPI treebeard 7.0.3 | 추측 | 전체(페이지 트리) |
| 패키지 | P6 | 위험 | Pillow 9.5.0은 wagtail 요구(`>=9.1.0`)는 충족한다. 하지만 3.12용 바이너리가 있는지 확인하지 못했다. 최신 13.0.0은 `>=3.11` | pip list, PyPI Pillow | 추측 | 이미지 전부 |
| 패키지 | P7 | 위험 | 새로 딸려 오는 의존성: django-ninja, pydantic, django-permissionedforms, laces, django-tasks, modelsearch, swapper. 특히 django-tasks·modelsearch는 검색 색인 방식과 설정에 영향을 줄 수 있으나 설정 요건은 확인하지 못했다 | PyPI wagtail 8.1.1 `requires_dist`; 6.4 노트(색인이 django-tasks 경유) | 문서+추측 | 검색 |
| 패키지 | P8 | 위험 | wagtailfontawesome `<1.2`: 최신 1.2.1(2020)의 메타데이터는 `wagtail>=1.4.0`, `Django>=1.7.1`이라 상한은 없지만 Django 6·Py3.12 지원은 명시가 없다. 대체 패키지(`-v6`, `wagtail-font-awesome`)는 PyPI에 없다(404) | `base.txt:4`, `templates/includes/head.html:30-31`, PyPI | 확인+문서+추측 | 전 화면(푸터 아이콘) |
| 패키지 | P9 | 위험 | django-debug-toolbar `>=3.2,<4` → 최신 9.0.0(`django>=5.2`). 코드가 운영에서도 필수로 임포트한다 | `base.txt:5`, `urls.py:5,24`, `settings/base.py:66,78` | 확인+문서 | 전체(기동) |
| 패키지 | P10 | 위험 | django-dotenv 1.4.1(최신 1.4.2, 2017): Django 6·Py3.12 지원 명시 없음 | `base.txt:2`, `wsgi.py`(`dotenv.read_dotenv`), PyPI | 확인+추측 | 전체(기동) |
| 패키지 | P11 | **막음(운영)** | elasticsearch==5.5.3. Wagtail 6.0에서 ES 5·6 백엔드가 제거됐다. 7.2부터 ES 9/OpenSearch이고 검색은 modelsearch로 옮겨졌다. 운영이 ES를 쓰는지는 모른다 | `production.txt:2`, `production.py:51,54,62`, 6.0·7.2 노트 | 확인+문서 | 검색 |
| 패키지 | P12 | 위험(운영) | 운영 의존성의 핀이 낡았다: dj-database-url==0.4.1(`:4`), uwsgi `<2.1`(`:5`), whitenoise `<5.1`(`:7`), boto3==1.9.189(`:8`), google-cloud-storage==1.20.0(`:9`), django-storages `<1.9`(`:10`), botocore `<1.13`(`:12`), aws-requests-auth(`:13`), django-redis==5.2.0(`:14`), django_cache_url==2.0.0(`:15`).<br>• 현재 최신판에서 Django 6.0을 명시한 것: whitenoise 6.12.0, django-redis 7.0.0(`Django>=5.2`), django-cache-url 3.4.6.<br>• 명시가 없는 것: django-storages 1.14.6, uwsgi 2.0.31. | `production.txt`, PyPI | 확인+문서 | 전체(배포) |
| 패키지 | P13 | 낮음 | Django 6.0의 Python 요건은 3.12 이상이다. 3.12 자체는 wagtail 8.1(3.11~3.15)과 겹치므로 조합은 가능하다 | Django FAQ 표, 업그레이드 가이드 | 문서 | — |
| 코드 | C1 | **막음** | `wagtail.core.*` 임포트가 5.0에서 제거됐다. 3.0 노트가 `wagtail updatemodulepaths` 도구를 안내한다 | `urls.py:9`, `base/models.py:16-17`, `blocks.py:3`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `navigation_tags.py:3`, `load_initial_data.py:8`, `settings/base.py:60`; 3.0·5.0 노트 | 확인+문서 | 전체(기동) |
| 코드 | C2 | **막음** | 마이그레이션 파일이 `wagtail.core.blocks/fields`를 직접 임포트한다. 마이그레이션 로드 단계에서 실패한다 | `base/migrations/0001:8-9`·`0002`, `blog/…/0001:10-11`·`0003`, `breads/…/0001:8-9`·`0003`, `locations/…/0001:9-10`·`0003` | 확인; 실패 양상은 추측 | 전체(데이터) |
| 코드 | C3 | **막음** | `wagtail.admin.edit_handlers`와 `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`이 5.0에서 제거됐다. `PageChooserPanel`은 `page_type` 등을 안 쓰면 `FieldPanel`로 대체된다 | `base/models.py:8,19`, `blog/models.py:13,16,18`, `breads/models.py:7,14`, `locations/models.py:10,13`; 3.0·5.0 노트 | 확인+문서 | 전체(기동) |
| 코드 | C4 | **막음** | `wagtail.contrib.modeladmin`이 6.0에서 제거됐다. 대체는 `wagtail-modeladmin` 2.5.0(`Wagtail>=7.0`, Django 6.0 명시)이다 | `settings/base.py:57`, `base/wagtail_hooks.py:1-2,71-72`; 6.0 노트, PyPI | 확인+문서 | 관리자 화면만(방문자 기능 무관) |
| 코드 | C5 | **막음** | `Query` 임포트: `wagtail.search.models.Query` → `wagtail.contrib.search_promotions.models.Query`(5.0 안내, 6.0에서 `wagtail.search`에서 완전히 빠짐) | `search/views.py:6,38-41`; 5.0·6.0 노트 | 확인+문서 | 검색(결과 화면이 500) |
| 코드 | C6 | **막음** | `WAGTAILSEARCH_BACKENDS`의 `INDEX` 옵션이 7.2에서 deprecated, 8.0에서 제거됐다(`INDEX_PREFIX`로 교체). 노트는 ES/OpenSearch 백엔드를 말한다. 이 저장소의 DB 백엔드에도 해당하는지는 확인하지 못했다 | `settings/base.py:179-183`; 7.2·8.0 노트 | 확인+문서; DB 백엔드는 추측 | 검색 |
| 코드 | C7 | 위험 | 검색 구현: DB 백엔드에서 모델 3개를 하드코딩하고 결과 라벨도 모델명에 묶여 있다. 7.2에서 검색이 modelsearch로 바뀌었다. `INSTALLED_APPS`의 `wagtail.search`(`base.py:53`)나 백엔드 경로가 그대로인지는 확인하지 못했다 | `search/views.py:17-35`, `search_results.html:20-22`; 7.2 노트 | 확인; 변경 여부는 추측 | 검색 |
| 코드 | C8 | 낮음 | `classname="full"` 지원이 4.0에서 제거됐다. `FieldRowPanel` 안의 `classname="col6"`은 노트에서 찾지 못했다 | `base/models.py:55-56,128,254,319,359,362-363`, `blog/models.py:80-81,155`, `breads/models.py:126,173`, `locations/models.py:122,167-168,171`; 4.0 노트 | 확인+문서; `col6`은 추측 | 관리자 화면만 |
| 코드 | C9 | 위험 | 문의 폼: `FormPage`/`FormField`는 `AbstractEmailForm`을 쓴다. 노트의 관련 변경은 3.0 `clean_name` 정리와 `form_data` JSON 변환, 6.1 제출 목록 뷰의 `ordering`→`default_ordering`(커스텀 뷰에만 해당)이다. `clean_name` 마이그레이션은 이미 있다 | `base/models.py:331-365`, `base/migrations/0005_formfield_clean_name.py`; 3.0·6.1 노트 | 확인+문서; 직접 영향은 추측 | 문의(제출 저장·메일) |
| 코드 | C10 | 위험 | `get_context(self, request)` 오버라이드. 시그니처 변경은 노트에서 찾지 못했다 | `blog/models.py:170`, `breads/models.py:208`, `locations/models.py:114,201` | 확인; 영향은 추측 | 블로그·빵·매장 |
| 코드 | C11 | 위험(운영) | Django 5.1에서 `DEFAULT_FILE_STORAGE`, `STATICFILES_STORAGE`가 제거됐다. 설정은 조용히 무시되어 업로드가 S3/GCS가 아니라 로컬로, 정적 파일이 해시 없이 처리될 수 있다 | `production.py:92,101,110`; Django 5.1 노트 | 확인+문서 | 이미지·정적 파일(운영) |
| 코드 | C12 | 낮음 | `USE_L10N`(5.0 제거)은 남아 있을 뿐이다. `DEFAULT_AUTO_FIELD`는 AutoField로 명시되어 6.0의 기본값 변경(BigAutoField)을 받지 않는다. 프로젝트 코드에는 `length_is`, `ifequal`, `ugettext`, `pytz`, `index_together`, `api_fields` 사용이 없다(검색 결과 0건) | `settings/base.py:91,152`; Django 5.0·6.0 노트 | 확인+문서 | — |
| 코드 | C13 | 위험 | 외부 연동 API: 3개 엔드포인트를 그대로 등록한다. 8.1은 "v2 API는 변경 없이 유지"이고 8.2부터 deprecation 경고, 9.0에서 제거 예정이다. 응답 항목이 같은지는 노트로 확정할 수 없다. 스냅샷을 비교해야 한다 | `api.py:1-18`; 8.1 노트 | 확인+문서; 응답 동일성은 추측 | **외부 API** |
| 코드 | C14 | 위험 | 사이트맵과 리다이렉트: 8.1에서 i18n이 켜져 있으면 사이트맵에 모든 로케일 페이지가 들어가고, 리다이렉트는 live 페이지 이동일 때만 자동 생성된다 | `urls.py:19`, `settings/base.py:87,189`; 8.1 노트 | 확인+문서 | 메뉴·링크 보존 |
| 코드 | C15 | 낮음 | 매장 영업 상태: `is_open()`이 시간대 없는 `datetime.now()`를 쓰고 `TIME_ZONE='UTC'`다. 업그레이드가 바꾸는 부분은 아니다 | `locations/models.py`(`is_open`), `settings/base.py:148,154` | 확인; 영향 없음은 추측 | 매장 |
| 템플릿 | T1 | 위험 | `self` 변수를 곳곳에서 쓴다(`head.html:16-23`, `base.html:7`, `blog_page.html:6`, `gallery_page.html:5`, `blocks/*.html`). 8.0·8.1 노트에는 제거 언급이 없다. 3.0~7.3 노트를 훑은 에이전트도 `self`를 찾지 못했다 | 템플릿 파일 | 확인; 동작은 추측 | 제목·메타·블록 렌더 |
| 템플릿 | T2 | 낮음 | 렌디션: 7.3에서 JPEG 품질 85→76, AVIF 80→61(새 렌디션에만 적용). 8.0에서 AVIF/WebP를 PNG로 바꾸지 않는다 | `{% image %}` 사용 템플릿 전반; 7.3·8.0 노트 | 문서 | 이미지 화질 |
| 템플릿 | T3 | 낮음 | 리치텍스트 처리가 6.1부터 `html.parser`로 바뀌었다(html5lib 의존 제거). 출력 HTML이 미세하게 달라질 수 있다 | `home_page.html`(`promo_text|safe`), `base/models.py` 리치텍스트 필드; 6.1 노트 | 문서; 화면 영향은 추측 | 홈·본문 |
| 템플릿 | T4 | 낮음 | `{% wagtailuserbar %}`가 4.2부터 웹 컴포넌트다. 로그인한 편집자에게만 보인다 | `base.html`; 4.2 노트 | 확인+문서 | 방문자 무관 |
| 프런트 | F1 | 낮음 | ☰ 단추와 드롭다운은 jQuery 1.12.4 + Bootstrap 3 JS에 의존한다. 업그레이드가 직접 건드리지 않는다. 정적 파일 서빙(C11)이 틀어지면 같이 깨진다 | `base.html` 하단, `static/js/` | 확인; 위험은 추측 | 메뉴 |
| 프런트 | F2 | 위험 | Font Awesome CSS가 wagtailfontawesome에 묶여 있다(P8). 푸터 아이콘이 이를 쓴다 | `head.html:30-31`, `includes/footer.html:9-18` | 확인; 동작은 추측 | 푸터 |
| 프런트 | F3 | 낮음 | Google 지도: 키가 소스에 하드코딩되어 있고 외부 서비스라 업그레이드와 무관하다 | `settings/base.py:176`, `location_page.html` | 확인 | 매장 |
| 데이터 | D1 | **막음(시드)** | 시드 파일 `bakerydemo.json`에 `locale` 항목이 없다(페이지 31개 모두, `wagtailcore.locale` 레코드도 없음). 7.3은 "fixture는 `locale_id`를 명시해야 한다"고 한다. `load_initial_data`와 `app.json` postdeploy가 이 파일을 쓴다 | fixture 직접 집계(확인), `load_initial_data.py:41`, `app.json`; 7.3 노트 | 확인+문서; 실패 양상은 추측 | 데이터 시드 |
| 데이터 | D2 | **막음(마이그레이션)** | StreamField 컬럼 8개의 JSON 변환: 프로젝트 마이그레이션에는 `use_json_field`가 없다. 5.0은 "새 정의에는 `use_json_field=True` 필수(5.0 이전 마이그레이션은 예외)", 6.0은 "인수 불필요"다. 새 마이그레이션이 필요하며, 현재 DB 컬럼이 텍스트인지는 열어 보지 못했다 | `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`; `.travis.yml:24`(`makemigrations --check`) | 확인+문서; DB 상태는 추측 | 블로그·빵·매장·홈 본문 |
| 데이터 | D3 | 위험 | 시드에 `wagtailsearch.query` 3건, `querydailyhits` 3건이 있다. `Query`가 6.0에서 `wagtail.search`를 떠났으므로 모델 라벨이 달라지면 `loaddata`가 실패할 수 있다 | fixture 집계(확인); 6.0 노트 | 확인+추측 | 검색 기록 |
| 데이터 | D4 | 위험 | 색인: 7.2에서 검색이 modelsearch로 바뀌었고 7.2는 `update_index` 재실행을 권한다. 색인 테이블 변화는 확인하지 못했다 | `load_initial_data.py:42`; 7.2 노트 | 확인+문서; 영향은 추측 | 검색 |
| 데이터 | D5 | 낮음 | 개발 DB는 SQLite다. Django 5.1은 SQLite 3.31 이상, Wagtail 3.0은 JSON1 확장을 요구한다. docker-compose의 PostgreSQL 판은 확인하지 못했다(Django 5.2는 14 이상) | `settings/base.py:116-121`; Django 5.1·5.2, Wagtail 3.0 노트 | 문서; 환경은 추측 | 전체 |

## 체크리스트 기능별 위험 요약
- **메뉴**: P1~P4(기동), T1, F1.
- **블로그·빵·매장**: C1~C3, C10, D2. 매장 영업 문구는 C15.
- **검색**: C5(임포트가 깨짐), C6, C7, D3, D4가 겹쳐 있어 가장 위험하다.
- **문의**: C9와 `AbstractEmailForm` 저장·메일 경로. 직접 영향은 추측이다.
- **외부 API**: C13. 8.1에서는 유지되지만 8.2부터 경고, 9.0에서 제거 예정이라 업그레이드 뒤에도 수명이 정해져 있다.
- **데이터**: D1~D4. 기존 DB를 올리는 경로와 시드 로드 경로가 다르게 깨질 수 있다.
