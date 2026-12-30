// 브라우저의 요청을 백엔드(FastAPI)에 대신 보내고, 받은 응답을 브라우저에 전달합니다. 이 파일은 서버에서만 실행됩니다
// 예: 브라우저가 /api/products?page=1 을 요청하면 http://고정외부IP/products?page=1 에 요청합니다
// 배우는 것: 서비스 API 키를 브라우저에 보내지 않고 서버에서 넣기, SSE 응답을 받는 대로 전달하기
// 직접 하기: 요청 헤더에 서비스 API 키 넣기(TODO 4)

import { cookies } from "next/headers";

// 백엔드에 전달하는 주소의 첫 부분입니다. 관리자 주소(admin)는 없으므로, 공개된 화면을 거쳐 재고를 바꿀 수 없습니다
const ALLOWED_PATHS = ["products", "images", "signup", "me", "orders", "chat"];

export const maxDuration = 60; // 요청 하나를 처리하는 시간의 한도(초). Vercel 에 배포했을 때 적용됩니다

async function forward(request: Request, { params }: { params: Promise<{ path: string[] }> }) {
  // process.env: 환경 변수를 읽습니다. 내 컴퓨터는 .env.local, Vercel 은 Environment Variables 에 적은 값입니다
  if (!process.env.API_URL) {
    return Response.json({ detail: "환경 변수 API_URL 이 없습니다." }, { status: 500 });
  }
  const { path } = await params; // /api/ 뒤의 주소. /api/chat/stream 이면 ["chat", "stream"] 입니다
  const backend = process.env.API_URL.replace(/\/$/, ""); // 주소 끝에 / 를 적었으면 지웁니다
  const url = new URL(`${backend}/${path.join("/")}${new URL(request.url).search}`);
  if (!ALLOWED_PATHS.includes(url.pathname.split("/")[1])) {
    return Response.json({ detail: "없는 주소입니다." }, { status: 404 });
  }

  const headers = new Headers({ "Content-Type": "application/json" });
  // TODO 4: 요청 헤더 X-API-Key 에 환경 변수 SERVICE_API_KEY 의 값을 넣습니다
  // 형식: headers.set("헤더 이름", process.env.환경변수이름 ?? ""); ?? "" 는 값이 없으면 빈 글자를 쓴다는 뜻입니다

  const token = (await cookies()).get("token")?.value; // 로그인할 때 쿠키에 저장한 로그인 토큰
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(url, {
    method: request.method,
    headers,
    body: request.method === "GET" ? undefined : await request.text(),
    cache: "no-store", // 받은 응답을 저장해 두지 않고 매번 새로 요청합니다
  }).catch(() => null);
  if (!response) {
    return Response.json({ detail: "백엔드에 연결하지 못했습니다. API_URL 과 VM 을 확인합니다." }, { status: 502 });
  }

  // 앱이 꺼져 있으면 nginx 가 JSON 이 아닌 오류 페이지를 보냅니다. 화면에 보여 줄 수 있게 안내로 바꿉니다
  if (!response.ok && !response.headers.get("Content-Type")?.includes("json")) {
    const detail = `백엔드가 오류로 응답했습니다(${response.status}). VM 에서 앱의 로그를 확인합니다.`;
    return Response.json({ detail }, { status: response.status });
  }

  // response.body 는 백엔드가 보내는 대로 읽을 수 있는 스트림입니다. 다 받을 때까지 기다리지 않고 그대로 전달합니다
  return new Response(response.body, {
    status: response.status,
    headers: {
      "Content-Type": response.headers.get("Content-Type") ?? "application/json",
      // no-transform: 중간 서버가 응답을 모아 압축하지 않게 합니다. 상담 답을 받는 대로 화면에 보여 주는 데 필요합니다
      "Cache-Control": path[0] === "images" && response.ok ? "public, max-age=86400" : "no-cache, no-transform",
    },
  });
}

export { forward as GET, forward as POST };
