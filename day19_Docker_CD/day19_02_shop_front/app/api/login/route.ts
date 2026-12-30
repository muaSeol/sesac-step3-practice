// 로그인과 로그아웃을 처리합니다. 로그인 토큰을 브라우저의 쿠키에 저장하고, 로그아웃하면 지웁니다
// httpOnly 쿠키: 브라우저가 요청마다 자동으로 보내지만, 화면의 JavaScript 코드는 읽을 수 없는 값입니다

import { cookies } from "next/headers";

// POST /api/login: 백엔드의 /login 에 아이디와 비밀번호를 보내고, 받은 토큰을 쿠키에 저장합니다
export async function POST(request: Request) {
  const backend = process.env.API_URL?.replace(/\/$/, ""); // 주소 끝에 / 를 적었으면 지웁니다
  const response = await fetch(`${backend}/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: await request.text(),
  }).catch(() => null);
  if (!response) {
    return Response.json({ detail: "백엔드에 연결하지 못했습니다. API_URL 과 VM 을 확인합니다." }, { status: 502 });
  }
  if (!response.ok) {
    // 401 은 아이디나 비밀번호가 틀렸을 때, 422 는 입력 형식이 틀렸을 때입니다. 나머지는 백엔드의 문제입니다
    const detail = [401, 422].includes(response.status)
      ? "아이디 또는 비밀번호를 확인해 주십시오."
      : `백엔드가 오류로 응답했습니다(${response.status}). VM 에서 앱의 로그를 확인합니다.`;
    return Response.json({ detail }, { status: response.status });
  }
  const { token } = await response.json();
  (await cookies()).set("token", token, {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production", // 배포한 화면에서는 https 로만 보냅니다
    sameSite: "lax", // 다른 사이트에서 보낸 POST 요청에는 쿠키를 넣지 않습니다
    maxAge: 60 * 60, // 1시간. 백엔드의 로그인 토큰이 만료되는 시간과 같습니다
  });
  return Response.json({ ok: true });
}

// DELETE /api/login: 쿠키를 지워 로그아웃합니다
export async function DELETE() {
  (await cookies()).delete("token");
  return Response.json({ ok: true });
}
