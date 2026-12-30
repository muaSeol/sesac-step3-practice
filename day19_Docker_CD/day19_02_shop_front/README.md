# 6단계 Next.js 화면을 배포한 백엔드에 연결하기

5단계까지 배포한 쇼핑몰은 화면이 없는 API 서비스입니다. 여기에 Next.js 로 만든 화면을 연결합니다. 먼저 내 컴퓨터에서 실행해 VM 의 백엔드와 통신하는지 확인하고, Codex 로 Vercel 에 배포한 뒤 다시 확인합니다.

**Next.js** 는 React 로 화면을 만들고, 서버에서 실행하는 코드도 함께 쓸 수 있는 웹 프레임워크입니다. 화면 코드는 완성되어 있고, 서비스 API 키를 넣는 한 줄(TODO 4)을 직접 채웁니다.

## 01. 요청이 가는 길

<img src="docs/front_flow.webp" width="720" alt="브라우저가 Next.js 서버의 /api/ 주소로 요청하면, 내 컴퓨터나 Vercel 에서 실행 중인 Next.js 서버가 서비스 API 키와 로그인 토큰을 헤더에 넣어 VM 의 nginx 로 보내고, nginx 가 app 에 전달하는 그림">

브라우저는 VM 에 직접 요청하지 않고 Next.js 서버의 `/api/...` 에 요청합니다. Next.js 서버가 VM 에 대신 요청하고, 받은 응답을 브라우저에 전달합니다.

- **서비스 API 키가 브라우저에 보이지 않습니다.** 키는 Next.js 서버의 환경 변수에만 있습니다
- **로그인 토큰을 자바스크립트가 읽을 수 없는 쿠키에 둡니다.** 화면에 나쁜 코드가 끼어들어도 토큰을 꺼내 가지 못합니다
- **`https` 화면에서도 `http` 백엔드를 쓸 수 있습니다.** Vercel 의 주소는 `https` 이고, 브라우저는 `https` 페이지가 `http` 주소로 직접 보내는 요청을 막습니다. 서버끼리의 요청은 막지 않습니다

브라우저와 Vercel 사이는 암호화되지만, Vercel 과 VM 사이는 `http` 라 암호화되지 않습니다. 실제 서비스에서는 VM 에 도메인을 연결하고 nginx 에 인증서를 넣어 이 구간도 `https` 로 바꿉니다.

<details>
<summary><b>참고자료: 브라우저가 백엔드에 직접 요청해도 되는지</b> (눌러서 펼치기)</summary>

직접 요청하는 구조도 많이 쓰고, 아래를 갖추면 안전합니다.

- 백엔드의 주소도 `https` 로 엽니다
- 백엔드의 **CORS** 설정에 우리 화면의 주소만 적습니다. CORS 는 다른 주소의 화면이 백엔드의 응답을 읽어도 되는지 정하는 설정입니다. 브라우저만 지키는 규칙이라 로그인 확인을 대신하지 못합니다
- 서비스 API 키는 쓰지 않습니다. 브라우저에 보낸 값은 누구나 볼 수 있습니다

오늘 만든 VM 에는 도메인과 인증서가 없어 Next.js 서버를 거치는 구조를 씁니다. 어느 구조든 가입한 회원은 상담을 계속 요청할 수 있으므로, 실제 서비스에서는 회원마다 요청 횟수를 제한해 모델 비용을 관리합니다.

</details>

| 파일 | 하는 일 |
|---|---|
| `app/page.tsx` | 상품, 내 주문, 상담 탭이 있는 첫 화면 |
| `components/` | 로그인, 상품, 주문, 상담 화면. 브라우저에서 실행됨 |
| `app/api/[...path]/route.ts` | `/api/` 로 온 요청을 VM 의 백엔드에 전달. 서버에서 실행됨(TODO 4) |
| `app/api/login/route.ts` | 로그인 토큰을 자바스크립트가 읽을 수 없는 쿠키에 저장. 서버에서 실행됨 |
| `package.json`, `package-lock.json` | 쓰는 패키지와 정확한 버전의 목록 |
| `vercel.json` | Vercel 이 서버 코드를 실행할 지역. 서울(`icn1`) |
| `AGENTS.md` | 개발 서버를 처음 실행할 때 Next.js 가 만드는 파일. Codex 같은 AI 코딩 도구가 읽는 안내 |

## 02. 설치하고 저장소 만들기

이 단계의 명령은 모두 **내 컴퓨터**에서 실행합니다.

- [ ] Node.js 가 설치되어 있는지 보기. `v26` 으로 시작하면 됩니다. 명령을 찾을 수 없거나 버전이 낮으면 [Node.js 설치](https://sookmyung-sesac-ai-classroom.vercel.app/docs/setup-nodejs) 문서대로 설치합니다

  ```bash
  node --version
  npm --version
  ```

  두 명령은 버전을 출력합니다. `node` 는 자바스크립트를 실행하고, `npm` 은 패키지를 설치합니다.

- [ ] 이 폴더를 복사해 `shop-front` 폴더 만들기. `shop-backend` 와 같은 `sesac` 폴더 안에 생깁니다

  ```bash
  cd ~/sesac/sesac-step3-practice
  uv run 복사.py shop-front
  ```

- [ ] VS Code 에서 `shop-front` 폴더를 열고 새 터미널에서 패키지 설치하기

  ```bash
  npm install
  ```

  | 파이썬에서 쓰던 것 | Next.js 프로젝트 |
  |---|---|
  | `uv sync` | `npm install` |
  | `pyproject.toml`, `uv.lock` | `package.json`, `package-lock.json` |
  | `.venv` | `node_modules` |
  | `uv run uvicorn ... --reload` | `npm run dev` |

- [ ] GitHub 에서 `shop-front` 저장소를 README 없이 빈 채로 만들기. **Public** 으로 만듭니다
- [ ] 코드 올리기. `사용자이름` 은 내 GitHub 사용자 이름입니다

  ```bash
  git init
  git branch -M main
  git remote add origin https://github.com/사용자이름/shop-front.git
  git add .
  git commit -m "쇼핑몰 화면"
  git push -u origin main
  ```

  Git 명령의 뜻은 `shop-backend` 의 `README.md` 02절 표에 있습니다.

화면을 `shop-backend` 와 다른 저장소에 두면, 화면만 고쳤을 때 백엔드를 다시 배포하지 않습니다.

## 03. 내 컴퓨터에서 실행하기

- [ ] `shop-front` 폴더의 `.env.local` 을 열어 `API_URL` 과 `SERVICE_API_KEY` 에 값이 있는지 보기. `복사.py` 가 `shop-backend/.env` 의 값을 넣어 둡니다. 비어 있으면 같은 값을 적습니다

  `.env.local` 은 `shop-backend` 의 `.env` 와 같은 역할입니다. Next.js 프로젝트에서는 내 컴퓨터에서만 쓰는 값을 이 이름의 파일에 적습니다. 폴더마다 환경 파일은 하나이고, 둘 다 저장소에 올라가지 않습니다.

- [ ] 개발 서버를 실행하고 브라우저에서 `http://localhost:3000` 열기. 코드를 고치면 화면에 바로 반영되고, 끝낼 때는 `Ctrl+C` 를 누릅니다

  ```bash
  npm run dev
  ```

- [ ] 상품 사진이 보이는지 보기. VM 의 PostgreSQL 에 있는 상품입니다
- [ ] 아이디 `hong`, 비밀번호 `hong1234` 로 로그인해 상품을 하나 주문하고, **내 주문** 에 그 주문이 보이는지 보기
- [ ] **상담** 에서 질문하기. 아직 `서비스 API 키가 필요합니다.` 가 나옵니다

## 04. 직접 하기

- [ ] TODO 4: `app/api/[...path]/route.ts` 에서 백엔드로 보내는 요청 헤더에 서비스 API 키 넣기
- [ ] **상담** 에서 `재고가 있는 조명을 추천해 줘` 를 보내기. 진행 안내가 먼저 나오고, 답이 이어서 조금씩 나옵니다

  <img src="docs/chat.webp" width="640" alt="상담 탭에서 재고가 있는 조명을 추천해 줘 라고 질문한 화면. 상품을 찾고 있습니다, 답을 쓰고 있습니다 라는 진행 안내 아래에 답이 이어서 나오고 있음">

- [ ] 브라우저의 개발자 도구(`F12`, Mac 은 `Cmd+Option+I`)에서 **Network** 탭을 열고 다시 질문하기. `stream` 요청을 눌러 **Request Headers** 에 `X-API-Key` 가 없는지 봅니다. 키는 Next.js 서버가 VM 에 보낼 때 넣습니다

### SSE 를 화면에서 읽는 순서

백엔드는 17일차에 만든 SSE 를 그대로 보냅니다. `components/chat.tsx` 에서 아래 순서로 읽습니다.

1. `fetch` 로 `/api/chat/stream` 에 질문을 보냅니다
2. `response.body.getReader()` 로 응답을 받는 대로 읽습니다
3. 읽은 글자를 모으다가 빈 줄(`\n\n`)이 나오면 그 앞까지를 이벤트 하나로 읽습니다
4. 이벤트 이름이 `status` 이면 진행 안내에 더하고, `token` 이면 답에 이어 붙이고, `done` 이면 끝냅니다

## 05. Codex 로 Vercel 에 배포하기

GitHub 저장소를 Vercel 프로젝트에 연결해 두면 main 에 push 할 때마다 Vercel 이 배포합니다. 3일차에 연결한 Vercel MCP 를 씁니다. 순서는 연결, 환경 변수 등록, push 입니다.

- [ ] Vercel 이 새 저장소를 볼 수 있게 하기. [vercel.com/new](https://vercel.com/new) 의 저장소 목록에 `shop-front` 가 없으면 **Adjust GitHub App Permissions** 를 눌러 `shop-front` 를 더합니다. **Import** 는 누르지 않습니다
- [ ] VS Code 에서 `shop-front` 폴더를 연 채 Codex 의 새 채팅에 보내기

  ```text
  Vercel MCP 로 내 GitHub 저장소 https://github.com/사용자이름/shop-front 을 Vercel 프로젝트에 연결해 줘. 프로젝트 이름은 소문자로 shop-front-사용자이름 이야. 지금은 연결만 하고 다른 설정은 바꾸지 마. 끝나면 프로젝트가 잘 연결되었는지 확인해서 알려 줘
  ```

  Codex 가 접근 승인 링크를 주면 3일차처럼 Vercel 에 로그인한 브라우저에서 열고, 같은 대화에 `승인했습니다` 를 보냅니다.

- [ ] [vercel.com](https://vercel.com) 에서 새 프로젝트를 열고, 왼쪽 메뉴의 **Environment Variables** 에 두 값을 등록하기. 환경은 **Production** 을 고르고 **Save** 를 누릅니다. Codex 도 Vercel MCP 로 등록할 수 있지만, 그러려면 키의 값을 채팅에 보내야 합니다. 그래서 화면에 직접 넣습니다

  | Name | Value |
  |---|---|
  | `API_URL` | `http://고정외부IP` |
  | `SERVICE_API_KEY` | `.env.local` 에 적은 값 |

- [ ] TODO 4 를 commit 하고 push 하기. Vercel 이 배포를 시작합니다

  ```bash
  git add .
  git commit -m "서비스 API 키를 서버에서 넣기"
  git push
  ```

- [ ] Codex 에 배포 결과 물어보기

  ```text
  Vercel MCP 로 방금 push 한 shop-front-사용자이름 배포가 끝났는지 확인해 줘. 실패했으면 로그에서 원인을 찾아 알려 줘. 코드나 설정은 아직 고치지 마
  ```

  Codex 가 배포마다 새로 생기는 긴 주소를 알려 줄 수 있습니다. 그 주소는 Vercel 에 로그인해야 열리므로, 아래 06절의 주소를 씁니다.

## 06. 배포한 화면에서 확인하기

- [ ] `https://shop-front-사용자이름.vercel.app` 을 열고 03절과 04절에서 한 로그인, 주문, 상담을 다시 하기
- [ ] 내 컴퓨터에서 한 주문이 **내 주문** 에 함께 보이는지 보기. 두 화면이 같은 백엔드와 DB 를 씁니다
- [ ] 휴대전화에서도 같은 주소로 열어 보기

| | 내 컴퓨터 | Vercel |
|---|---|---|
| 화면 주소 | `http://localhost:3000` | `https://shop-front-사용자이름.vercel.app` |
| Next.js 를 실행하는 곳 | `npm run dev` 를 실행한 내 컴퓨터 | Vercel 의 서울 지역 |
| 환경 변수를 두는 곳 | `.env.local` | 프로젝트의 **Environment Variables** |
| 백엔드 | VM 의 `http://고정외부IP` | VM 의 `http://고정외부IP` |

## 07. 안 될 때

| 보이는 것 | 할 일 |
|---|---|
| PowerShell 에서 `npm.ps1 파일을 로드할 수 없습니다` | `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` 를 실행하고 다시 하기 |
| `환경 변수 API_URL 이 없습니다.` | 내 컴퓨터는 `.env.local` 의 이름과 위치, Vercel 은 **Environment Variables** 확인 |
| `백엔드에 연결하지 못했습니다.` | VM 이 켜져 있는지, `API_URL` 이 `http://` 로 시작하는지 확인. 브라우저에서 `http://고정외부IP/health` 를 열어 보기 |
| 상담에서 `서비스 API 키가 필요합니다.` | TODO 4 를 채웠는지, 키가 VM 의 `.env` 와 같은지 확인 |
| `로그인이 필요합니다.` | 로그인은 한 시간 동안 유지됨. 로그아웃하고 다시 로그인 |
| Codex 가 저장소를 찾지 못함 | 05절의 첫 항목대로 Vercel 의 GitHub 앱에 `shop-front` 를 더하기 |
| 환경 변수를 고쳤는데 배포한 화면이 그대로임 | 바꾼 값은 새로 배포할 때 적용됨. commit 을 하나 더 push 하기 |
