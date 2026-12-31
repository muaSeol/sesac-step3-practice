#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""실습 파일을 다른 저장소 폴더로 복사합니다. Mac 과 Windows 의 터미널에서 같은 명령을 씁니다.

    uv run 복사.py shop-backend       19일차 폴더로 새 폴더 만들기
    uv run 복사.py 20 shop-backend    이미 있는 폴더에 20일차 파일 더하기

실습 저장소 옆에 있는 폴더(예: ~/sesac/shop-backend)로 복사합니다.
"""

import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
DAY = REPO / "day19_Docker_CD"
HOMEWORK = DAY / "day19_hw_01_idol_deploy"

# 실습 폴더를 통째로 복사해 새로 만드는 폴더: 이름, 실습 폴더, 환경 파일의 이름, 값을 가져올 환경 파일
NEW_FOLDERS = {
    "shop-backend": (DAY / "day19_01_shop_deploy", ".env", REPO / ".env"),
    "shop-front": (DAY / "day19_02_shop_front", ".env.local", REPO.parent / "shop-backend" / ".env"),
}
# 이미 있는 폴더에 더하는 파일: 이름, 파일이 있는 폴더, 파일 이름
ADD_FILES = {
    "idol-chatbot": (HOMEWORK, ["DEPLOY.md", "AGENTS.md", "images/deploy.svg"]),
    "idol-front": (HOMEWORK / "idol-front", ["AGENTS.md"]),
    "sesac-miniapp": (DAY / "day19_weekend_miniapp", ["Dockerfile", ".dockerignore", "compose.yaml"]),
    "miniapp-front": (HOMEWORK / "idol-front", ["AGENTS.md"]),
}
# 20일차부터: 이미 있는 폴더에 그날 파일을 모두 더합니다. (일차, 이름): 파일이 있는 폴더, 이미 복사했는지 알아볼 그날의 새 파일
DAY_FOLDERS = {
    ("20", "shop-backend"): (REPO / "day20_Observability" / "day20_02_shop_observability", "courier/main.py"),
    ("20", "idol-chatbot"): (REPO / "day20_Observability" / "day20_hw_01_idol_trace", "TRACE.md"),
}
# 그날 .env 에 새로 필요한 이름
DAY_ENV_NAMES = {"20": ["LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY", "LANGFUSE_BASE_URL"]}
SKIP = shutil.ignore_patterns(".env", ".env.local", ".venv", "node_modules", ".next", "__pycache__", "*_cache")


def read_env(path):
    """환경 파일에서 값이 있는 줄을 읽습니다. 파일이 없으면 빈 딕셔너리를 돌려줍니다."""
    text = path.read_text(encoding="utf-8-sig") if path.exists() else ""
    pairs = [line.partition("=") for line in text.splitlines()]
    return {key.strip(): value.strip() for key, _, value in pairs if value.strip()}


def make_env(example, target, values):
    """.env.example 의 줄마다 이름이 같은 값을 채워 환경 파일을 만듭니다. 없는 값은 비워 둡니다."""
    lines = example.read_text(encoding="utf-8").splitlines()
    filled = [line + values.get(line[:-1], "") if line.endswith("=") else line for line in lines]
    target.write_text("\n".join(filled) + "\n", encoding="utf-8")


def make_folder(name):
    """실습 폴더를 복사해 새 폴더를 만들고, 내 키가 든 환경 파일도 만듭니다."""
    source, env_name, env_source = NEW_FOLDERS[name]
    target = REPO.parent / name
    if target.exists():
        sys.exit(f"{target} 폴더가 이미 있어 복사하지 않았습니다. 새로 시작하려면 폴더 이름을 바꾼 뒤 다시 실행합니다.")
    shutil.copytree(source, target, ignore=SKIP)
    make_env(target / ".env.example", target / env_name, read_env(env_source))
    print(f"{target} 폴더를 만들었습니다. 환경 파일은 {env_name} 입니다.")


def add_files(name):
    """이미 있는 폴더에 오늘 파일을 더합니다. 이름이 같은 파일은 오늘 파일로 바뀝니다."""
    source, files = ADD_FILES[name]
    target = REPO.parent / name
    if not target.is_dir():
        sys.exit(f"{target} 폴더가 없습니다. 폴더의 위치와 이름을 확인합니다.")
    for file in files:
        (target / file).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(source / file, target / file)
        print(f"{target / file}")
    if name == "idol-chatbot" and not (target / ".env").exists():  # 어제 .env 를 만들지 않았을 때
        copy_env(target)
    print("파일을 복사했습니다.")


def copy_env(target):
    """실습 저장소의 .env 를 복사합니다. .gitignore 에 .env 가 없으면 GitHub 에 올라갈 수 있어 복사하지 않습니다."""
    ignore = target / ".gitignore"
    if (REPO / ".env").exists() and ignore.exists() and ".env" in ignore.read_text(encoding="utf-8").split():
        shutil.copy(REPO / ".env", target / ".env")
        print(f"{target / '.env'}")


def add_start_code():
    """어제 과제를 마친 상태의 챗봇 코드를 idol-chatbot 폴더에 복사합니다."""
    source = HOMEWORK / "start_code"
    target = REPO.parent / "idol-chatbot"

    def ignore_files(directory, names):
        ignored = SKIP(directory, names)
        if Path(directory) == source and (target / "README.md").exists():
            ignored.add("README.md")
        return ignored

    shutil.copytree(source, target, ignore=ignore_files, dirs_exist_ok=True)
    print(f"{target} 에 시작 코드를 복사했습니다.")


def add_day(day, name):
    """이미 있는 폴더에 그날 파일을 더하고, .env 에 새로 필요한 줄을 더합니다. 두 번째부터는 .env 만 고칩니다."""
    source, new_file = DAY_FOLDERS[day, name]
    target = REPO.parent / name
    if not target.is_dir():
        sys.exit(f"{target} 폴더가 없습니다. 폴더의 위치와 이름을 확인합니다.")
    if (target / new_file).exists():
        print(f"{day}일차 파일은 이미 복사했습니다. 내가 고친 내용이 지워지지 않게 파일은 그대로 둡니다.")
    else:
        copy_day_files(source, target)
        print(f"{target} 에 {day}일차 파일을 복사했습니다.")
    add_env_lines(target / ".env", DAY_ENV_NAMES[day])


def copy_day_files(source, target):
    """그날 파일을 복사합니다. 덮어쓸 파일에 commit 하지 않은 내용이 있으면 멈춥니다. 실습 안내(README.md, docs/images)는 복사하지 않습니다."""
    paths = sorted(path.relative_to(source) for path in source.rglob("*") if path.is_file())
    guides = [path for path in paths if path.name == "README.md" or path.parts[:2] == ("docs", "images")]
    files = [path.as_posix() for path in paths if path not in guides and "__pycache__" not in path.parts]
    command = ["git", "status", "--porcelain", "--", *files]
    changed = subprocess.run(command, cwd=target, capture_output=True, text=True, encoding="utf-8").stdout
    if changed:
        sys.exit(f"아래 파일에 commit 하지 않은 내용이 있어 복사하지 않았습니다. 먼저 commit 합니다.\n{changed}")
    for file in files:
        (target / file).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(source / file, target / file)
        print(file)


def add_env_lines(env, names):
    """.env 에 값이 없는 이름만 더합니다. 값은 실습 저장소의 .env 에서 가져옵니다. 이미 있는 값은 고치지 않습니다."""
    if not env.exists():
        print(f"{env} 가 없어 환경 변수는 더하지 않았습니다.")
        return
    values, mine = read_env(REPO / ".env"), read_env(env)
    missing = [name for name in names if name not in mine]
    found = [name for name in missing if name in values]
    lines = env.read_text(encoding="utf-8-sig").splitlines()
    kept = [line for line in lines if line.partition("=")[0].strip() not in found]  # 값이 빈 줄은 새 줄로 바꿉니다
    env.write_text("\n".join([*kept, *(f"{name}={values[name]}" for name in found)]) + "\n", encoding="utf-8")
    print(".env 에 더한 이름:", ", ".join(found) or "없음")
    if len(found) < len(missing):
        print("실습 저장소의 .env 에 값이 없는 이름:", ", ".join(name for name in missing if name not in values))


def main():
    """명령 뒤에 적은 이름에 맞는 파일을 복사합니다."""
    if tuple(sys.argv[1:]) in DAY_FOLDERS:
        add_day(*sys.argv[1:])
        return
    name = sys.argv[1] if len(sys.argv) == 2 else ""
    if name in NEW_FOLDERS:
        make_folder(name)
    elif name in ADD_FILES:
        add_files(name)
    elif name == "idol-start":
        add_start_code()
    else:
        names = [*NEW_FOLDERS, *ADD_FILES, "idol-start", *(" ".join(key) for key in DAY_FOLDERS)]
        sys.exit("복사할 이름을 적습니다: " + ", ".join(names))


if __name__ == "__main__":
    main()
