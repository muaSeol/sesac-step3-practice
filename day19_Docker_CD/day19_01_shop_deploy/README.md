# 19일차 실습 쇼핑몰 배포와 CD

어제 만든 `shop-ci` 저장소의 쇼핑몰을 nginx, 앱, PostgreSQL 세 컨테이너로 구글 클라우드의 VM 에 배포합니다. 5단계를 마치면 PR 을 main 에 병합할 때마다 GitHub Actions 가 코드를 검사하고, 이미지를 만들어 GHCR 에 올리고, VM 에 배포합니다. 6단계에서는 Next.js 화면을 Vercel 에 배포해 이 서비스에 연결합니다.

<img src="docs/deploy/images/cd_flow.webp" width="720" alt="PR 에서는 check 만 실행하고, main 에 병합하면 check, image, deploy 가 차례로 실행됨. image 는 이미지를 빌드해 GHCR 에 올리고, deploy 는 VM 이 GHCR 에서 이미지를 받아 실행하게 함">

## 01. 오늘 더하거나 바꾸는 파일

| 파일 | 하는 일 | TODO |
|---|---|---|
| `Dockerfile` | 쇼핑몰 이미지를 만드는 순서 | TODO 1 |
| `.dockerignore` | 이미지에 넣지 않을 파일의 목록 | - |
| `compose.yaml` | 세 컨테이너(nginx, app, db)를 실행하는 설정 | TODO 2-1 ~ 2-3 |
| `nginx.conf` | nginx 가 요청을 앱에 전달하는 설정 | TODO 2-4 |
| `.github/workflows/ci.yml` | 어제 만든 검사 job 아래에 더하는 이미지 job 과 배포 job | TODO 3 |
| `app/db/`, `app/core/deps.py` | SQLite 대신 PostgreSQL 에 연결 | - |
| `app/db/shop.sql` | 테이블과 샘플 데이터 | - |
| `app/api/deps.py`, `app/main.py` | 상담과 관리자 요청의 서비스 API 키 확인 | - |
| `app/api/version.py` | 배포한 commit 과 시각을 알려 주는 API | - |
| `tests/` | PostgreSQL 을 쓰는 테스트, 서비스 API 키와 배포 버전의 테스트 | - |
| `vm-startup.sh` | VM 이 처음 켜질 때 Docker 를 설치하는 스크립트 | - |

## 02. 시작하기

오늘 실습은 어제 만든 `shop-ci` 저장소에 이어서 합니다. `shop-ci` 저장소가 없으면 아래의 접힌 안내대로 먼저 만듭니다.

- [ ] 실습 저장소에서 19일차 폴더 받기

  ```bash
  cd ~/sesac/sesac-step3-practice
  uv run 업데이트.py
  ```

- [ ] VS Code 에서 `shop-ci` 폴더를 열고 새 터미널 열기. 내 컴퓨터에서 실행하는 명령은 모두 이 폴더에서 실행합니다
- [ ] `git status` 를 실행해 commit 하지 않은 파일이 있으면 먼저 commit 하기
- [ ] main 의 최신 코드에서 새 브랜치 만들기

  ```bash
  git switch main
  git pull
  git switch -c container
  ```

- [ ] 오늘 실습 폴더의 내용을 `shop-ci` 에 덮어 복사하기. 이름이 같은 파일은 오늘 파일로 바뀝니다

  Mac

  ```bash
  cp -r ../sesac-step3-practice/내작업/day19_Docker_CD/day19_01_shop_deploy/. .
  ```

  Windows(PowerShell)

  ```powershell
  cp -r -Force ../sesac-step3-practice/내작업/day19_Docker_CD/day19_01_shop_deploy/* .
  ```

- [ ] 패키지 파일 둘을 다시 복사하고 설치하기. PostgreSQL 에 연결하는 패키지 `psycopg` 가 더해졌습니다. `shop.db` 와 Streamlit 화면 `front/` 는 이제 쓰지 않으므로 지웁니다. 화면은 6단계에서 Next.js 로 바꿉니다

  ```bash
  cp ../sesac-step3-practice/pyproject.toml .
  cp ../sesac-step3-practice/uv.lock .
  uv sync
  git rm -r -f shop.db front
  ```

- [ ] 탐색기의 `shop-ci` 폴더 맨 위에 `Dockerfile`, `compose.yaml`, `nginx.conf` 가 있는지 보고 commit 하기

  ```bash
  git add .
  git commit -m "배포 파일 추가"
  ```

어제 안내가 적힌 `README.md` 는 이 파일로 바뀝니다. 어제 내용은 commit 기록에 남아 있습니다.

<details>
<summary><b>shop-ci 저장소가 없으면</b> (눌러서 펼치기)</summary>

오늘 폴더에는 어제 실습을 마친 코드가 모두 들어 있습니다. 위에서 19일차 폴더를 받은 뒤, 나머지 항목 대신 아래 순서로 새 저장소를 만듭니다.

- [ ] GitHub 에서 `shop-ci` 저장소를 README 없이 빈 채로 만들기. **Public** 으로 만듭니다
- [ ] 오늘 폴더와 패키지 파일 셋을 새 폴더 `shop-ci` 로 복사하기

  ```bash
  cd ~/sesac/sesac-step3-practice/내작업
  cp -r day19_Docker_CD/day19_01_shop_deploy ../../shop-ci
  cp ../pyproject.toml ../../shop-ci
  cp ../uv.lock ../../shop-ci
  cp ../.python-version ../../shop-ci
  cd ../../shop-ci
  ```

- [ ] 새 저장소에 올리고 오늘 쓸 브랜치 만들기. `사용자이름` 은 내 GitHub 사용자 이름입니다

  ```bash
  git init
  git branch -M main
  git remote add origin https://github.com/사용자이름/shop-ci.git
  git add .
  git commit -m "쇼핑몰 서비스와 CI 워크플로"
  git push -u origin main
  git switch -c container
  ```

- [ ] VS Code 에서 `shop-ci` 폴더 열기

</details>

## 03. 실습 순서

| 단계 | 하는 일 | 교재 | TODO |
|---|---|---|---|
| 1 | SSH 키와 VM 을 만들고 VS Code 의 터미널에서 VM 에 접속하기 | [1단계](docs/deploy/1_vm.md) | - |
| 2 | nginx 이미지로 웹 서버를 실행하며 Docker 와 Compose 익히기 | [2단계](docs/deploy/2_docker_basics.md) | - |
| 3 | Dockerfile 을 채워 쇼핑몰 이미지 만들기 | [3단계](docs/deploy/3_dockerfile.md) | 1 |
| 4 | nginx, 앱, PostgreSQL 을 Compose 로 함께 실행하고 배포 주소로 접속하기 | [4단계](docs/deploy/4_compose.md) | 2 |
| 5 | main 에 병합하면 이미지를 GHCR 에 올리고 VM 에 자동으로 배포하기 | [5단계](docs/deploy/5_ghcr_cd.md) | 3 |
| 6 | Next.js 화면을 내 컴퓨터에서 실행하고, Vercel 에 배포해 백엔드에 연결하기 | 실습 저장소의 `내작업/day19_Docker_CD/day19_02_shop_front/README.md` | 4 |

명령을 실행하는 곳은 둘입니다. 교재의 명령 위에 **내 컴퓨터** 또는 **VM** 이라고 적었습니다.

| 표시 | 실행하는 곳 |
|---|---|
| **내 컴퓨터** | VS Code 에서 연 `shop-ci` 폴더의 터미널. 코드를 고치고 GitHub 에 올림 |
| **VM** | VS Code 에서 터미널을 하나 더 열고 `ssh` 로 VM 에 접속한 터미널. `docker` 명령으로 컨테이너를 실행함 |

## 04. 확인할 것

- [ ] 브라우저에서 `http://고정외부IP/docs` 가 열립니다
- [ ] 서비스 API 키 없이 보낸 상담 요청은 로그인했어도 401 이고, 서비스 API 키를 넣으면 답이 옵니다
- [ ] 컨테이너를 지우고 다시 만들어도 주문과 상담 대화가 남아 있습니다
- [ ] PR 에서는 `check` 만 실행되고, main 에 병합하면 `image` 와 `deploy` 까지 실행됩니다
- [ ] `/version` 의 `git_sha` 가 main 의 마지막 commit 과 같습니다
- [ ] 내 컴퓨터와 Vercel 에서 실행한 화면 모두 로그인, 주문, 상담이 됩니다

VM 은 켜져 있는 동안 요금이 나옵니다. 과제 채점이 끝난 뒤 쓰지 않을 때는 [VM 준비](https://sookmyung-sesac-ai-classroom.vercel.app/docs/guide-vm-setup) 문서의 순서대로 중지합니다.

## 데이터 출처

상품과 사진은 어제와 같은 [Amazon Berkeley Objects](https://amazon-berkeley-objects.s3.amazonaws.com/index.html)(Amazon.com 제공, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/))입니다. 상품 이름은 짧은 한국어로 고쳤고, 재고와 회원, 주문은 연습용 샘플 데이터입니다.
