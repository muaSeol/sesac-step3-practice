// 로그인과 회원 가입 입력 칸입니다

import { useState } from "react";

export function Login({ onLogin }: { onLogin: () => void }) {
  const [isSignup, setIsSignup] = useState(false);
  const [message, setMessage] = useState("");

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); // 브라우저가 페이지를 새로 여는 기본 동작을 막습니다
    const body = JSON.stringify(Object.fromEntries(new FormData(event.currentTarget)));
    const response = await fetch(isSignup ? "/api/signup" : "/api/login", { method: "POST", body });
    if (!response.ok) {
      const { detail } = await response.json();
      // 입력 형식이 틀린 422 는 detail 이 글이 아니라 목록이므로 안내를 따로 씁니다
      setMessage(
        typeof detail === "string"
          ? detail
          : "아이디는 영문 소문자와 숫자 3~20자, 비밀번호는 8~50자, 이름은 1~20자로 적습니다.",
      );
    } else if (isSignup) {
      setIsSignup(false);
      setMessage("가입했습니다. 로그인해 주십시오.");
    } else {
      onLogin();
    }
  }

  return (
    <form className="login" onSubmit={submit}>
      <input name="login_id" placeholder="아이디" autoComplete="username" required />
      <input
        name="password"
        type="password"
        placeholder="비밀번호"
        autoComplete={isSignup ? "new-password" : "current-password"}
        required
      />
      {isSignup && <input name="name" placeholder="이름" required />}
      <button className="primary">{isSignup ? "가입하기" : "로그인"}</button>
      <button type="button" onClick={() => setIsSignup(!isSignup)}>
        {isSignup ? "로그인으로 돌아가기" : "회원 가입"}
      </button>
      {message && <p>{message}</p>}
    </form>
  );
}
