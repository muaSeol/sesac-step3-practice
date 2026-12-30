# 19일차 과제 01 바이브코딩 버추얼 아이돌 챗봇 배포와 CD

어제 테스트와 CI 를 붙인 `idol-chatbot` 저장소의 챗봇을 nginx 뒤에 두어 내 VM 에 쇼핑몰과 함께 배포하고, main 에 병합하면 자동으로 다시 배포되게 합니다. 이때 GitHub Actions 가 만든 이미지를 GHCR(GitHub 의 컨테이너 이미지 저장소)에 올리고 VM 이 받습니다. 챗봇의 기능은 그대로 두고 배포에 필요한 것만 더합니다.

<img src="images/deploy.svg" width="720" alt="PR 에서 검사하고 main 에 병합하면 이미지를 빌드해 GHCR 에 올리고 VM 이 받아 실행함. VM 하나에서 쇼핑몰은 80 포트, 챗봇은 8001 포트의 nginx 를 거쳐 챗봇 앱이 응답하고, 회원과 대화는 볼륨에 저장함">

## 01. 요구사항

- **대상 사용자:** 배포 주소로 챗봇을 쓰는 팬과, 챗봇의 코드를 고치는 나
- **해결할 문제:** 챗봇을 내 컴퓨터에서만 쓸 수 있고, 코드를 고칠 때마다 VM 에 손으로 배포해야 합니다
- **핵심 기능:** VM 에 배포, main 에 병합하면 자동 배포
- **설계 조건:** 쇼핑몰이 실행 중인 VM 을 함께 씁니다. VM 에는 Codex 가 없습니다
- **완료 기준:** 작은 변경을 PR 로 병합하면 손대지 않아도 배포 주소에 반영되고, 전에 나눈 대화가 남아 있습니다

### 필수 확인 항목

| 확인할 항목 | 기대하는 결과 |
|---|---|
| 실행 | 쇼핑몰은 80 포트, 챗봇은 8001 포트에서 함께 실행됨. 챗봇은 nginx 와 챗봇 앱 두 컨테이너. VM 을 다시 켜도 챗봇이 다시 실행됨 |
| 상태와 버전 | `/health` 와 `/version` 이 서비스 API 키 없이 응답함. `/health` 는 `{"status": "ok"}` 를 돌려줌. `/version` 은 `git_sha`(배포한 commit)와 `deployed_at`(배포한 시각. VM 을 다시 켜도 바뀌지 않음)을 알려 줌 |
| 서비스 API 키 | 서비스 API 키(요청 헤더 `X-API-Key`)가 없는 대화 요청과 매니저 요청은 로그인했어도 401. 대화의 모델 호출은 0번. 화면(`front`)과 `requests.http` 는 서비스 API 키를 넣어 보냄 |
| 주소와 키 | 화면과 `requests.http` 는 API 주소와 서비스 API 키를 `.env` 의 `API_URL`, `SERVICE_API_KEY` 에서 읽음. 서비스 API 키 값은 다른 파일에 적지 않음 |
| 데이터 | 다시 배포해도 회원과 대화가 남음 |
| 사진 부탁 | VM 에서 사진을 부탁받으면 새 사진 없이, 오류로 끝나지 않고 답함 |
| 배포 | main 에 병합하면 검사를 통과한 뒤 GitHub Actions 가 이미지를 빌드해 GHCR 에 올리고, VM 은 받아서 실행함. PR 에서는 배포하지 않음 |
| 비밀 값 | `.env` 는 GitHub 저장소와 이미지에 없음 |

## 02. 파일 구조

어제의 `idol-chatbot` 저장소에서 작업합니다. 과제를 마치면 아래 파일이 더해지거나 바뀝니다.

```text
idol-chatbot/
├── README.md             # 어제 과제의 기록. 그대로 둠
├── DEPLOY.md             # 이 안내와 오늘의 기록
├── AGENTS.md             # Codex 가 지킬 규칙(오늘 것으로 바꿈)
├── Dockerfile            # 2단계에서 만듦
├── .dockerignore         # 2단계에서 만듦
├── compose.yaml          # 2단계에서 만듦
├── nginx.conf            # 2단계에서 만듦
├── app/, front/, tests/  # 2단계에서 고침
├── docs/, requests.http  # 2단계에서 고침
├── outputs/              # 화면 캡처
└── .github/workflows/    # 4단계에서 CI 워크플로에 자동 배포를 더함
```

## 03. 준비

어제 과제의 PR 이 main 에 병합돼 있어야 합니다. 마치지 못했으면 아래 접힌 안내를 먼저 봅니다.

- [ ] 새 자료를 받은 뒤, `idol-chatbot` 의 main 을 최신으로 만들고 새 브랜치 만들기. commit 하지 않은 파일이 있으면 먼저 commit 합니다

  ```bash
  cd ~/sesac/sesac-step3-practice
  uv run 업데이트.py
  cd ~/sesac/idol-chatbot
  git switch main
  git pull
  git switch -c deploy
  ```

- [ ] 같은 터미널에서 오늘의 안내와 규칙, 그림 복사하기

  ```bash
  cp ../sesac-step3-practice/내작업/day19_Docker_CD/day19_hw_01_idol_deploy/DEPLOY.md .
  cp ../sesac-step3-practice/내작업/day19_Docker_CD/day19_hw_01_idol_deploy/AGENTS.md .
  cp ../sesac-step3-practice/내작업/day19_Docker_CD/day19_hw_01_idol_deploy/images/deploy.svg images
  ```

- [ ] VS Code 의 **File > Open Folder** 로 `idol-chatbot` 폴더를 열고, Codex 에서 새 대화 시작하기. 이제부터 이 폴더의 `DEPLOY.md` 에 기록합니다

<details>
<summary>어제 과제를 마치지 못했으면</summary>

`start_code` 폴더에는 어제 과제를 마친 상태의 챗봇이 들어 있습니다. 내 상태에 맞는 순서를 고릅니다.

**`idol-chatbot` 의 main 을 GitHub 에 push 한 적이 있으면:** 위의 첫 단계로 브랜치 `deploy` 를 만든 뒤, 내가 만든 코드를 지웁니다. 지운 파일은 Git 기록에 남아 있습니다.

```bash
rm -r app
rm -r front
rm -r tests
rm -r .github
```

이어서 `start_code` 를 복사하고, 위의 안내와 규칙, 그림 복사 단계로 갑니다.

Mac:

```bash
cp -r ../sesac-step3-practice/내작업/day19_Docker_CD/day19_hw_01_idol_deploy/start_code/. .
```

Windows(PowerShell):

```powershell
cp -r -Force ../sesac-step3-practice/내작업/day19_Docker_CD/day19_hw_01_idol_deploy/start_code/* .
```

어제 Rulesets 에서 고른 검사와 이름이 다르면 PR 을 병합할 수 없습니다. PR 을 열어 새 검사가 한 번 실행된 뒤, Rulesets 에서 그 검사로 바꿉니다.

**push 한 적이 없으면:** 위의 첫 단계는 `uv run 업데이트.py` 까지만 실행합니다. 전에 만든 `idol-chatbot` 폴더가 있으면 이름을 `idol-chatbot-old` 로 바꿉니다. GitHub 에 `idol-chatbot` 저장소가 없으면 README 없이 **Public** 으로 만듭니다.

```bash
mkdir ~/sesac/idol-chatbot
cd ~/sesac/idol-chatbot
```

이 폴더에서 위의 `start_code` 복사 명령을 실행한 뒤, 아래 명령을 이어 실행합니다. `사용자이름` 은 내 GitHub 사용자 이름입니다. `git status` 목록에 `.env`, `idol.db`, `photos/` 가 없는지 보고 commit 합니다.

```bash
git init
git branch -M main
git remote add origin https://github.com/사용자이름/idol-chatbot.git
git add .
git status
git commit -m "버추얼 아이돌 챗봇 시작"
git push -u origin main
git switch -c deploy
```

그다음 위의 안내와 규칙, 그림 복사 단계로 갑니다.

</details>

## 04. TODO 정리

1~4단계는 필수입니다. 심화는 선택입니다. 코드 블록 안은 Codex 에게 보낼 말의 예입니다. 복사한 뒤 괄호 부분을 내가 정한 것으로 바꿉니다. 모르는 용어나 근거가 없는 선택이 보이면 정하기 전에 Codex 에게 되묻습니다.

**Codex 모델:** 설계와 구현 계획을 받을 때는 모델 버튼에서 **GPT-6.1 Terra High** 로 바꿉니다. 구현과 결과 확인은 평소의 **GPT-6 Luna High** 로 해도 됩니다.

### 1단계 배포 설계

**목표:** 서비스 API 키를 어느 코드에서 확인할지, 데이터를 어디에 저장할지 정합니다.

- [ ] Codex 에게 내 설계를 설명하고 보완할 점 묻기
  ```text
  이 챗봇을 내 VM 에 nginx 와 챗봇 앱 두 컨테이너로 배포하고, 밖에는 8001 포트의 nginx 만 열려고 해. 대화 요청과 매니저 요청의 서비스 API 키는 (확인할 계층이나 파일)에서 확인하고, 다시 배포해도 회원과 대화가 남게 (데이터를 저장할 방법)으로 할 거야.
  DEPLOY.md 01절의 "필수 확인 항목" 표와 app 폴더, docs/api-spec.md 를 읽고, 이 설계에 부족한 점과 보완할 점을 이유와 함께 알려 줘. 파일은 아직 고치지 마
  ```
- [ ] 아래 질문으로 직접 검토하기

  | 검토할 것 | 스스로 답할 질문 |
  |---|---|
  | 서비스 API 키 | 서비스 API 키가 없으면 모델 비용이 드는 요청과, 비밀번호가 공개된 매니저 계정의 요청이 모두 막히는가? |
  | 저장 | 컨테이너를 지우고 새로 만들어도 남아야 하는 파일을 모두 컨테이너 밖에 저장하는가? |
  | 이미지 | 이미지에 들어가면 안 되는 파일이 빠져 있는가? |
  | 컨테이너 | 밖에서 바로 접속할 수 있는 것은 8001 포트의 nginx 뿐인가? |
  | VM | Codex 가 없는 곳에서 사진을 부탁받으면 어떻게 되는가? |
  | 보완할 점 | Codex 가 알려 준 것이 이 과제에 꼭 필요한가? |

- [ ] 보완할 점 가운데 반영할 것을 스스로 고르고, 05절의 "1단계"에 적기

### 2단계 배포할 수 있게 고치기

**목표:** 서비스 API 키 확인, `/health`, `/version` 을 더하고 데이터를 저장하는 위치를 바꾼 뒤, Dockerfile, compose.yaml, nginx.conf 를 만들어 테스트합니다.

- [ ] Codex 에게 구현 계획 요청하기. `사용자이름` 자리에는 내 GitHub 사용자 이름을 모두 소문자로 적어 보냅니다
  ```text
  DEPLOY.md 05절의 1단계를 다시 읽고, 거기 적은 대로 배포에 필요한 코드와 Dockerfile, compose.yaml, nginx.conf 를 만들고 docs/api-spec.md 도 맞춰 고치려고 해. 서비스 API 키 없는 대화와 매니저 요청, 앱을 다시 켠 뒤에 남는 회원과 대화, codex 명령이 없을 때의 사진 부탁은 tests 폴더에 테스트로 더해 줘. 챗봇 이미지 이름은 ghcr.io/사용자이름/idol-chatbot:latest 로 할게.
  구현 계획을 먼저 보여 줘
  ```
- [ ] 계획이 내가 정한 것과 같은지 읽어 보고, 승인한 뒤 구현하기
- [ ] 터미널의 `idol-chatbot` 폴더에서 서비스 API 키 값 만들기

  ```bash
  uv run python -c "import secrets; print(secrets.token_hex(16))"
  ```

- [ ] 실습 저장소 맨 위의 `.env` 를 `idol-chatbot` 폴더에 복사하기. 어제 복사했으면 건너뜁니다

  ```bash
  cp ../sesac-step3-practice/.env .
  ```

- [ ] `idol-chatbot` 의 `.env` 에 아래 두 줄을 더하기. 같은 이름의 줄이 이미 있으면 값만 바꿉니다

  ```text
  SERVICE_API_KEY=방금 만든 값
  API_URL=http://127.0.0.1:8001
  ```

- [ ] 네 명령을 직접 실행해 모두 통과하는지 보기

  ```bash
  uv run ruff check --fix
  uv run ruff format
  uv run mypy app
  uv run pytest -v
  ```

- [ ] 터미널 둘에서 서버와 화면을 켜고, 가입, 로그인, 대화가 되는지 보기. 화면에 오류가 나오면 오류 전체를 Codex 에게 보냅니다

  ```bash
  uv run uvicorn app.main:app --port 8001
  ```

  ```bash
  uv run streamlit run front/app.py
  ```

- [ ] `git status` 로 바뀐 파일을 보고 commit 한 뒤, push 해 PR 열기. 검사가 통과하면 병합합니다

  ```bash
  git add .
  git status
  git commit -m "챗봇을 배포할 수 있게 고치기"
  git push -u origin deploy
  ```

### 3단계 VM 에 첫 배포

**목표:** VM 에서 직접 명령을 실행해 챗봇을 배포하고, 배포 주소로 확인합니다.

- [ ] VM 이 중지돼 있으면 시작하고, VS Code 의 새 터미널에서 VM 에 접속해 저장소 받기. VM 이 없으면 [VM 준비](https://sookmyung-sesac-ai-classroom.vercel.app/docs/guide-vm-setup)를 먼저 합니다. `고정외부IP` 는 `shop-ip` 의 주소, `사용자이름` 은 내 GitHub 사용자 이름입니다

  ```bash
  ssh -i $HOME/.ssh/shop-vm student@고정외부IP
  cd ~
  git clone https://github.com/사용자이름/idol-chatbot.git
  cd idol-chatbot
  ```

- [ ] 내 컴퓨터의 `idol-chatbot` 폴더에서 `.env` 를 VM 으로 복사하기. VM 에 접속하지 않은 터미널에서 실행합니다

  ```bash
  scp -i $HOME/.ssh/shop-vm .env student@고정외부IP:idol-chatbot/.env
  ```

- [ ] VM 의 `~/idol-chatbot` 폴더에서 컨테이너를 만들고 확인하기. `compose.yaml` 의 이미지 이름은 `ghcr.io/사용자이름/idol-chatbot:latest` 이고 `사용자이름` 은 모두 소문자여야 합니다. 두 컨테이너의 상태가 `Up` 이고 마지막 명령에 `{"status":"ok"}` 가 나오면 됩니다. 나오지 않으면 몇 초 뒤 마지막 명령을 다시 실행하고, 그래도 안 되면 `docker compose logs --tail 50` 의 출력을 읽습니다. 지금 `/version` 의 두 값은 `unknown` 이어도 됩니다. 4단계의 자동 배포부터 값이 나옵니다

  ```bash
  docker compose up -d --build
  docker compose ps
  curl http://localhost:8001/health
  ```

- [ ] 방화벽 규칙 만들기. 순서는 사이트 문서 [VM 준비](https://sookmyung-sesac-ai-classroom.vercel.app/docs/guide-vm-setup)의 04절과 같고, 값만 아래처럼 정합니다

  | 항목 | 정할 값 |
  |---|---|
  | 이름 | `allow-idol-8001` |
  | 대상 태그 | `shop` |
  | 소스 IPv4 범위 | `0.0.0.0/0` |
  | 프로토콜과 포트 | TCP `8001` |

- [ ] 내 컴퓨터의 `.env` 에서 `API_URL` 을 `http://고정외부IP:8001` 로 바꾸고, `requests.http` 와 화면으로 확인하기. 배포 주소는 HTTP 라서 비밀번호와 서비스 API 키가 암호화되지 않습니다. 평소에 쓰는 비밀번호로 가입하지 않습니다. 서비스 API 키 없는 요청을 확인할 때는 먼저 로그인한 뒤, 대화 요청에서 `X-API-Key` 줄만 지우고 보냅니다. 확인하면 지운 줄을 되돌립니다

  | 확인할 것 | 기대하는 결과 |
  |---|---|
  | `/health` | 200 |
  | 로그인한 뒤 서비스 API 키 없이 보낸 대화 요청 | 401, `detail` 은 서비스 API 키 안내 |
  | 로그인한 뒤 서비스 API 키를 넣어 보낸 대화 요청 | 200, 아이돌의 답 |
  | 화면에서 사진 부탁 | 사진 없이 답이 옴 |

### 4단계 자동 배포(CD)

**목표:** main 에 병합하면 검사를 통과한 코드의 이미지가 GHCR 에 올라가고 VM 에서 실행되게 합니다.

- [ ] 내 컴퓨터에서 새 브랜치 만들기

  ```bash
  git switch main
  git pull
  git switch -c idol-cd
  ```

- [ ] 05절의 2단계와 3단계 기록 적기

- [ ] Codex 에게 자동 배포 설계를 설명하고 보완할 점 묻기
  ```text
  이 챗봇의 CI 워크플로에 자동 배포를 더하고 싶어.
  main 에 병합한 코드가 검사를 통과하면 배포하고, PR 에서는 배포하지 않으려고 해. 검사를 통과하면 이미지를 빌드해 GHCR 에 올리고, GitHub Actions 가 SSH 로 VM 에 접속해 ~/idol-chatbot 의 compose.yaml 과 nginx.conf 를 main 과 맞춘 뒤 올린 이미지를 받아 다시 실행하게 할 거야. 접속 정보는 GitHub Secrets 의 VM_HOST, VM_USER, VM_SSH_KEY 를 쓸게.
  .github/workflows 폴더와 compose.yaml 을 읽고, 이 설계에 부족한 점이나 보완할 점이 있는지 이유와 함께 알려 줘. 파일은 아직 고치지 마
  ```
- [ ] 아래 질문으로 직접 검토하기

  | 검토할 것 | 스스로 답할 질문 |
  |---|---|
  | 조건 | PR 에서는 배포하지 않는가? 검사가 실패하면 배포하지 않는가? |
  | 이미지 | 올린 이미지가 방금 병합한 commit 의 것인가? |
  | VM | `compose.yaml` 과 `nginx.conf` 가 main 과 같은가? `.env` 와 데이터는 그대로인가? |
  | 확인 | 새 컨테이너가 응답하지 않으면 job 이 실패하는가? |
  | 버전 | `/version` 에 배포한 commit 이 나오는가? |

- [ ] 반영할 항목을 고르고 05절의 "4단계"에 적은 뒤, Codex 에게 자동 배포 만들기 요청하기. 반영할 항목이 없으면 첫 문장을 "내 설계대로 할게" 로 바꿉니다
  ```text
  보완할 점 가운데 (고른 항목)을 내 설계에 더할게. 워크플로에 더할 내용을 먼저 보여 주고, 내가 승인하면 파일을 고쳐 줘
  ```
- [ ] 배포에만 쓰는 새 SSH 키를 VM 에서 만들기. 쇼핑몰의 개인키는 VM 에서 지웠고, GitHub Secrets 에 넣은 값은 다시 볼 수 없으므로 새로 만듭니다

  ```bash
  ssh-keygen -t ed25519 -f ~/.ssh/idol_deploy_key -C github-actions-idol -N ""
  cat ~/.ssh/idol_deploy_key.pub >> ~/.ssh/authorized_keys
  cat ~/.ssh/idol_deploy_key
  ```

- [ ] `idol-chatbot` 저장소의 **Settings > Secrets and variables > Actions** 에서 **New repository secret** 으로 셋 등록하기

  | 이름 | 넣을 값 |
  |---|---|
  | `VM_HOST` | VM 의 고정 외부 IP |
  | `VM_USER` | `student` |
  | `VM_SSH_KEY` | `cat ~/.ssh/idol_deploy_key` 의 출력 전체(`BEGIN` 줄부터 `END` 줄까지) |

- [ ] 내 컴퓨터에서 commit 하고 push 해 PR 열기. Codex 가 이미 commit 했으면 `git commit` 은 건너뜁니다. PR 화면에서 이미지를 올리는 job 과 배포 job 이 실행되지 않고 건너뛰는지 보기

  ```bash
  git add .
  git commit -m "챗봇 자동 배포 더하기"
  git push -u origin idol-cd
  ```

- [ ] 검사가 통과하면 병합하고, **Actions** 탭에서 이미지를 올리는 job 과 배포 job 이 성공하는지 보기. 실패하면 로그의 오류를 Codex 에게 보내 고칩니다. Secrets 만 고쳤으면 실패한 실행의 화면에서 **Re-run jobs > Re-run failed jobs** 를 누릅니다
- [ ] 배포에 성공했으면 VM 의 개인키 지우기

  ```bash
  rm ~/.ssh/idol_deploy_key
  ```

- [ ] 내 컴퓨터에서 main 을 받고 마지막 commit 값을 확인한 뒤, 배포 주소의 `/version` 과 비교하기

  ```bash
  git switch main
  git pull
  git log -1 --format=%H
  ```

- [ ] 화면에서 로그인해, 3단계에서 나눈 대화가 남아 있는지 보기. 이번 자동 배포는 컨테이너를 새로 만든 재배포입니다
- [ ] main 을 받은 뒤 05절의 4단계 기록과 06절의 확인을 적고, 캡처(배포 job 성공, `/version`)와 함께 새 브랜치에서 commit 해 PR 로 병합하기. 이 병합으로도 다시 배포되므로, 배포 job 이 끝나면 `/version` 의 `git_sha` 가 새 commit 과 같은지 봅니다

  ```bash
  git switch -c deploy-record
  git add DEPLOY.md outputs
  git commit -m "배포 기록 더하기"
  git push -u origin deploy-record
  ```

### 심화 1 배포 주소의 버전을 자동으로 확인하기

**목표:** 배포가 끝나면 러너가 배포 주소의 `/version` 을 읽어, 이번 commit 이 아니면 job 이 실패하게 합니다.

- [ ] Codex 에게 설계를 설명하고 보완할 점 묻기
  ```text
  배포 job 의 마지막에, 러너가 배포 주소의 /version 을 읽어 git_sha 가 이번 commit 과 같은지 확인하는 step 을 더하려고 해. 배포 주소는 GitHub Secrets 의 VM_HOST 와 8001 포트로 만들 거야.
  .github/workflows 폴더의 워크플로를 읽고 보완할 점을 알려 줘. 파일은 아직 고치지 마
  ```
- [ ] 정한 뒤 구현해 PR 로 병합하고, 배포 job 의 로그에서 새 step 의 결과 보기

### 심화 2 multi-stage 빌드로 이미지 줄이기

**목표:** 실행에 필요한 것만 담아 이미지 크기를 줄입니다.

- [ ] 고치기 전에 VM 에서 `docker images` 를 실행해 챗봇 이미지의 크기 적기
- [ ] Codex 에게 설계를 묻기
  ```text
  Dockerfile 을 multi-stage 빌드로 바꿔 이미지를 줄이려고 해. 빌드 단계에서 패키지를 설치하고, 실행 단계에는 설치한 가상 환경과 코드만 담을 거야.
  지금 Dockerfile 을 읽고 보완할 점을 알려 줘. 파일은 아직 고치지 마
  ```
- [ ] 구현 계획을 승인해 구현하고 PR 로 병합한 뒤, `docker images` 의 크기와 `/health` 의 응답을 다시 보기

## 05. 기술적 의사결정

단계마다 정한 것을 내 말로 적습니다. 1단계는 브랜치 `deploy`, 2단계와 3단계, 4단계의 설계는 `idol-cd`, 4단계의 결과는 `deploy-record` 에서 적습니다. 근거에는 직접 확인한 출력, 로그, 문서 링크를 적습니다.

### 1단계 배포 설계
- 서비스 API 키를 확인하는 코드의 위치와 이유:
- 데이터를 저장하는 방법과 이유:
- 반영한 보완할 점, 반영하지 않은 것과 이유:

### 2단계 구현
- 직접 읽고 고친 것(`nginx.conf`, `compose.yaml` 포함):
- PR 주소:

### 3단계 첫 배포
- 배포 주소:
- 겪은 오류와 고친 방법:

### 4단계 자동 배포
- 정한 배포 조건, GitHub Actions 와 VM 에서 하는 일, 이유:
- PR 주소:
- 배포한 commit 과 `/version` 의 값:
- 자동 배포 뒤에 대화가 남았는지:

### 심화에서 한 것
- 고른 심화:
- 최종 결정과 이유:
- 결과:

## 06. 제출 전 확인

마친 항목은 `[ ]` 안에 알파벳 `v`를 적어 `[v]`로 바꿉니다.

- [ ] 01절의 필수 확인 항목을 모두 확인했습니다
- [ ] 테스트가 통과하고, PR 에서는 이미지를 올리거나 배포하지 않았습니다
- [ ] main 에 병합하면 자동으로 배포되고, `/version` 의 `git_sha` 가 마지막 commit 과 같았습니다
- [ ] `.env`, `idol.db`, `photos/` 를 GitHub 저장소에 올리지 않았습니다
- [ ] 기술적 의사결정을 내 말로 적었습니다

플로우업 23차 과제에 저장소 주소(예: `https://github.com/사용자이름/idol-chatbot`)와 배포 주소(예: `http://고정외부IP:8001/docs`)를 제출합니다. 채점할 때 배포 주소에 접속하므로, 제출한 뒤에도 VM 을 중지하지 않습니다. 마감은 12-31(목) 18:00 이고, 끝내지 못하면 01-04(월) 09:00 전까지 제출합니다.
