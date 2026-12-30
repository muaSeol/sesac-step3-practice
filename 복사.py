#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""실습 파일을 다른 저장소 폴더로 복사합니다. Mac 과 Windows 의 터미널에서 같은 명령을 씁니다.

    uv run 복사.py shop-backend

실습 저장소 옆에 있는 폴더(예: ~/sesac/shop-backend)로 복사합니다.
"""
import shutil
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


def main():
    """명령 뒤에 적은 이름에 맞는 파일을 복사합니다."""
    name = sys.argv[1] if len(sys.argv) == 2 else ""
    if name in NEW_FOLDERS:
        make_folder(name)
    elif name in ADD_FILES:
        add_files(name)
    elif name == "idol-start":
        add_start_code()
    else:
        sys.exit("복사할 이름을 하나 적습니다: " + ", ".join([*NEW_FOLDERS, *ADD_FILES, "idol-start"]))


if __name__ == "__main__":
    main()
