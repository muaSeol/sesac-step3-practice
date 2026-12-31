# 19일차 컨테이너 배포와 CD

이 폴더에서 하는 일은 아래와 같습니다.

1. 어제까지 만든 쇼핑몰 서비스를 컨테이너 이미지로 만들어 구글 클라우드의 VM 에 배포합니다.
2. PR 을 main 에 병합하면 GitHub Actions 가 코드를 검사하고 VM 에 자동으로 배포하게 합니다.
3. Next.js 로 만든 화면을 내 컴퓨터와 Vercel 에서 실행해, 배포한 서비스에 연결합니다.
4. 과제에서는 버추얼 아이돌 챗봇을 같은 VM 에 배포해 CD 를 만들고, 챗봇의 Next.js 화면을 Vercel 에 배포합니다.

실습 01은 새 저장소 `shop-backend`에서, 실습 02는 새 저장소 `shop-front`에서, 과제는 어제의 `idol-chatbot`과 새 저장소 `idol-front`에서 합니다. 오늘 폴더의 파일을 각 저장소로 복사하는 명령은 아래 표의 안내 파일에 있습니다. 실습 순서와 과제 안내는 강의 사이트의 "19일차 함께 따라 하기 실습", "19일차 과제형 실습" 문서에 있습니다.

## 파일 안내

| 구분 | 파일 또는 폴더 | 하는 일 |
|---|---|---|
| 함께 따라 하기 실습 | `day19_01_shop_deploy/` | 실습 01: 쇼핑몰의 백엔드를 새 저장소 `shop-backend`에 올려 VM 에 배포하고, 서비스 API 키 확인과 자동 배포를 더함(TODO 1~3). 안내는 폴더의 `README.md` |
| 함께 따라 하기 실습 | `day19_02_shop_front/` | 실습 02: Next.js 화면을 내 컴퓨터에서 실행하고, Codex 로 Vercel 에 배포해 백엔드에 연결(6단계, TODO 4). 안내는 폴더의 `README.md` |
| 과제형 실습 | `day19_hw_01_idol_deploy/` | 과제 01 바이브코딩: 저장소 `idol-chatbot`의 챗봇을 같은 VM 의 8001 번 포트로 배포하고 CD 를 만든 뒤, Next.js 화면을 새 저장소 `idol-front`로 만들어 Vercel 에 배포함(필수 1~5단계, 심화 2개). 할 일과 제출 전 확인은 폴더의 `DEPLOY.md` |
| 주말 과제 | `day19_weekend_miniapp/` | 미니 앱의 FastAPI 백엔드를 VM 의 8002 번 포트로 배포하는 파일 셋. 안내는 강의 사이트의 "19일차 주말 과제" 문서 |

VM 과 방화벽 규칙을 만드는 화면은 강의 사이트의 [VM 준비](https://sookmyung-sesac-ai-classroom.vercel.app/docs/guide-vm-setup) 문서에 있습니다.

VS Code로 VM의 폴더와 터미널을 열려면 [VS Code Remote - SSH 접속 안내](day19_01_shop_deploy/docs/deploy/vscode-remote-ssh.md)를 봅니다.
