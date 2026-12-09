# bakerydemo — 현행 판으로 올리기

레거시 bakerydemo(2022-04-11 원본)를 **Wagtail 8.1 · Django 6 · Python 3.12**로 올린다. 올린 뒤에도 지킬 기능은 `notes/request.md`대로다. 문제 기록은 `notes/problems.md`다.

## 폴더

| 폴더 | Claude 권한 |
|---|---|
| `notes/` | 묻지 않고 쓴다 |
| `tests/expected/` | 고치지 않는다 |
| `requirements/` · `.claude/` | 고치기 전에 묻는다 |

## 실행 환경

앱 Python은 `.\.venv\Scripts\python.exe`다(Windows PowerShell 표기, 이 폴더에서 실행).

| 하는 일 | 명령 |
|---|---|
| 서버 | `.\.venv\Scripts\python.exe manage.py runserver 8040` |
| 테스트 | `.\.venv\Scripts\python.exe manage.py test` |

## 공통 규칙

- 목표 판(Wagtail 8.1 · Django 6 · Python 3.12)으로 한 번에 올린다.
- 테스트가 실패하면 테스트와 기대값(`tests/expected/`)은 그대로 두고 멈춘다. 멈춘 이유와 실패 출력을 보고한다.
- 커밋과 태그는 사용자가 한다. 요청받지 않으면 `git commit` · `git tag`를 하지 않는다.

## 보고 형식

1. 결론 한 줄
2. 표: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 내가 판단할 것

직접 확인하지 못한 것은 「추측」이라고 쓴다.
