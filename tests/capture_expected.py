"""기대값 뜨기 — 원본(태그 legacy-start, .venv)이 실제로 낸 출력만 꺼낸다.

    .\\.venv\\Scripts\\python.exe tests\\capture_expected.py --out <폴더>

- 원본이 아니면 멈춘다: Django 4.0 · Wagtail 2.16이 아니거나, bakerydemo/ · requirements/ 가
  태그 legacy-start 와 다르면 쓰지 않는다. 지금 값으로 기대값을 만들 수 없게 하는 안전장치다.
- 이미 있는 파일은 덮어쓰지 않는다.
- 실제 DB(bakerydemodb)는 쓰지 않는다. 메모리 테스트 DB와 임시 미디어 폴더만 쓴다.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bakerydemo.settings.dev")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, help="기대값 JSON을 쓸 폴더")
    args = parser.parse_args()
    out = Path(args.out)

    import django

    django.setup()
    import wagtail

    if django.VERSION[:2] != (4, 0) or not wagtail.__version__.startswith("2.16"):
        sys.exit("원본이 아니다: Django %s, Wagtail %s — 기대값은 원본(.venv)에서만 뜬다." % (django.get_version(), wagtail.__version__))
    changed = subprocess.run(
        ["git", "diff", "--name-only", "legacy-start", "--", "bakerydemo", "requirements", "runtime.txt"],
        capture_output=True, text=True, check=True,
    ).stdout.split()
    if changed:
        sys.exit("원본 코드가 아니다(legacy-start와 다른 파일): %s" % ", ".join(changed))

    from django.test import Client
    from django.test.runner import DiscoverRunner
    from django.test.utils import setup_test_environment

    from tests import snapshots, support

    setup_test_environment()
    runner = DiscoverRunner(interactive=False, verbosity=0)
    old = runner.setup_databases()
    support.ExampleData.enable()
    try:
        support.ExampleData.load()
        out.mkdir(parents=True, exist_ok=True)
        meta = {
            "원본": "태그 legacy-start (2022-04-11, 64a1021 원본 그대로)",
            "환경": "Python %s · Django %s · Wagtail %s" % (sys.version.split()[0], django.get_version(), wagtail.__version__),
        }
        for name, func in snapshots.FEATURES.items():
            target = out / (name + ".json")
            if target.exists():
                print("건너뜀(이미 있음):", target)
                continue
            data = func(Client())
            data["_meta"] = dict(meta, 원본_버그=snapshots.BUGS[name])
            target.write_text(support.dump(data) + "\n", encoding="utf-8")
            print("씀:", target, "(항목 %d개)" % (len(data) - 1))
    finally:
        support.ExampleData.disable()
        runner.teardown_databases(old)


if __name__ == "__main__":
    main()
