# bakerydemo 업그레이드 검증 기준

- 검증 기준 = 올리기 전후에 바뀌면 안 되는 기능과 「됐다」고 볼 조건, 고칠 수 있는 파일의 범위다.
- 목표와 규칙: `CLAUDE.md`. 지킬 기능의 출처: `notes/request.md`. 문제 목록: `notes/problems.md`(올릴 문제는 사람이 고른다).
- 테스트가 「맞다」고 볼 값은 **2022년 원본이 실제로 낸 출력**이다. 업무 규칙으로 계산한 값도, 업그레이드 도중의 화면 값도 아니다. 기대값은 `tests/expected/`에 있고 Claude는 고치지 않는다(`CLAUDE.md` 「폴더 규칙」).
- 기준 커밋: 태그 `legacy-start`(커밋 `e6ce35a`, 2022-04-11 원본 그대로). 변경 범위는 이 태그와 견준다.
- 표의 ⚠는 사람이 정해야 채워지는 칸이다. 채우지 않은 채 두었다.

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 유지할 기능 · 완료 기준 · 변경 범위 | 올리기 전 | 사람이 읽고 확정(초안은 Claude) |
| 유지할 기능 표의 「기대값」 칸 | 올리기 전, 원본 환경에서 | **사람**(`tests/expected/`는 Claude가 쓰지 않는다) |
| 변경 범위의 「고칠 파일」 | 올릴 문제를 고른 뒤 | 사람이 확정 |

## 목표

- Wagtail **8.1**, Django **6**, Python **3.12**로 올린다. 한 번에 올린다(`CLAUDE.md` 「공통 규칙」).
- 올린 뒤에도 유지할 기능(아래)이 2022 원본과 같은 출력을 낸다.
- 올리지 않는 것: 기능 추가, 화면 디자인 변경, 코드 정리. 업그레이드에 필요하지 않은 것은 고치지 않는다.

## 유지할 기능

출처는 `notes/request.md`의 「유지할 기능」이다. 기대값 칸은 원본 출력 파일(`tests/expected/…`)의 이름을 사람이 정해 채운다.

| 번호 | 지킬 기능 | 기대값 (2022 원본 출력) | 확인 방법 |
|---|---|---|---|
| F1 | 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 | ⚠ | 메뉴 항목 목록과 링크는 테스트. ☰ 동작은 사람이 화면에서 확인 |
| F2 | 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | ⚠ | 테스트(목록 순서 · 태그별 글) |
| F3 | 빵: 빵마다 원산지와 종류가 보인다 | ⚠ | 테스트(빵 목록 · 상세) |
| F4 | 매장: 영업시간과 영업 상태 문구가 보인다 | ⚠ | 테스트(영업시간 · 문구). 문구는 시각에 따라 달라지므로 기준 시각을 고정해야 한다 |
| F5 | 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 | ⚠ | 테스트(검색어별 결과 목록과 라벨) |
| F6 | 문의: 문의를 보내면 감사 화면이 뜬다 | ⚠ | 테스트(제출 → 감사 화면 · 저장된 제출 수) |
| F7 | 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 | ⚠ | 테스트(원본 응답 JSON과 비교). `/api/v2/images/` · `/documents/`도 같이 본다 |
| F8 | 데이터: DB의 페이지와 이미지가 그대로다 | ⚠ | 복사본 DB에서 페이지 수 · 이미지 수 · 본문 비교. 시드 규모(참고): 페이지 31, 이미지 37 |

- 영향 기능이 위 표에 없으면 알리고 사람이 넣을지 정한다.

## 완료 기준

아래를 모두 만족하면 「됐다」. 하나라도 빠지면 「됐다」가 아니다.

1. **목표 판**: 쓰는 가상환경의 Python이 3.12.x이고 `django`가 6.0.x, `wagtail`이 8.1.x다(`pip list` 출력으로 확인). ⚠ 어느 가상환경인지는 아래 「변경 범위」의 가상환경 항목을 사람이 정한 뒤에 확정한다.
2. **점검**: `manage.py check`가 `System check identified no issues`다. `manage.py makemigrations --check --dry-run`이 `No changes detected`다.
3. **테스트**: `manage.py test`가 `OK`이고, `Ran N tests`의 N이 0이 아니며 유지할 기능 F1~F8마다 테스트가 하나 이상 있다. 건너뛴 테스트(skipped)가 없다. `Found 0 test(s)` · `Ran 0 tests`는 통과가 아니다(2022 원본에서 지금 이렇게 나온다).
4. **기대값 불변**: 기대값을 커밋한 뒤 `git diff <기대값 커밋> -- tests/expected`가 비어 있다.
5. **API**: `/api/v2/pages/`, `/api/v2/images/`, `/api/v2/documents/` 응답이 원본 응답과 항목 이름 · 값이 같다. 다르면 차이를 적고 사람이 받아들였다고 기록한다.
6. **데이터**: 복사본 DB에 `migrate`가 오류 없이 끝나고 페이지 · 이미지가 그대로이며, 빈 DB에 `load_initial_data`가 끝까지 돈다. 실제 DB(`bakerydemodb`)는 건드리지 않았다.
7. **사람이 직접 확인**: ☰ 메뉴가 열린다. 문의를 보내면 감사 화면이 뜨고 관리자 제출 목록에 남는다. 매장 영업 상태 문구가 보인다. 골라서 올린 문제의 「완료 상태」(`notes/problems.md`)를 채웠다.
8. **범위와 커밋 전 점검**: `git diff legacy-start --stat`의 파일이 모두 아래 「고칠 파일」 안이고, `git status --short`에 셋업 산출물(가상환경 · 캐시 · DB · 키트 파일)이 없다. 커밋과 태그는 사람이 한다.

## 변경 범위

### 고칠 파일 (후보 — 올릴 문제를 고른 뒤 확정. 근거는 `notes/problems.md` · `notes/gap.md`)

| 영역 | 파일 | 관련 문제 |
|---|---|---|
| 의존성·런타임 | `requirements/base.txt` · `requirements/production.txt`(묻고 고친다) · `runtime.txt` · `Dockerfile` | PR-01, PR-02, PR-03, PR-08, PR-13, PR-14 |
| 설정 | `bakerydemo/settings/base.py` · `bakerydemo/settings/production.py` | PR-06, PR-07, PR-08, PR-14 |
| 주소·API | `bakerydemo/urls.py` · `bakerydemo/api.py` | PR-04, PR-10 |
| 앱 코드 | `bakerydemo/base/models.py` · `base/blocks.py` · `base/wagtail_hooks.py` · `base/templatetags/navigation_tags.py` · `blog/models.py` · `breads/models.py` · `locations/models.py` · `search/views.py` | PR-04, PR-06, PR-07, PR-11, PR-12 |
| 마이그레이션 | `bakerydemo/*/migrations/*.py` | PR-04, PR-05 |
| 관리 명령 | `bakerydemo/base/management/commands/load_initial_data.py` | PR-04, PR-09 |

- 템플릿(`bakerydemo/templates/`)은 기본적으로 고치지 않는다. PR-12 확인 결과로 고쳐야 하면 사람에게 먼저 묻는다.
- ⚠ 시드 `bakerydemo/base/fixtures/bakerydemo.json`은 원본 데이터다. 「locale」을 넣어야 하면(PR-09) 고치기 전에 사람에게 묻는다.

### 고치지 않을 파일

| 대상 | 이유 |
|---|---|
| `tests/expected/` | 2022 원본 출력이다(`CLAUDE.md` 「폴더 규칙」) |
| 원본 가상환경 `.venv/` | 원본 출력을 다시 뜰 수 있어야 한다. ⚠ `CLAUDE.md`의 실행 명령은 `.venv`를 쓰므로, 목표 판 환경을 어디에 만들지 사람이 정해야 한다 |
| 실제 DB `bakerydemodb` | 원본 데이터다(`settings/base.py:116-121`). 올리는 작업은 복사본으로만 한다. git이 추적하지 않아 되돌릴 수단이 없다 |
| `bakerydemo/static/` · `bakerydemo/base/fixtures/media/` | 프런트 자산과 미디어. 업그레이드가 바꾸지 않는다 |
| `.claude/settings.json` · `.claude/settings.local.json` | 권한 규칙이다. 묻고 고친다 |
| 키트(`..\setup\` · `..\.tools\`) | 저장소 밖 셋업 파일이다 |

## 하지 말 것

- 기대값 · 테스트를 맞추려고 고치지 않는다. 테스트가 실패하면 멈추고 보고한다.
- 목표 밖의 코드(기능 추가 · 디자인 변경)를 고치지 않는다.
- 커밋 · 태그 · push를 하지 않는다(사람이 한다).
