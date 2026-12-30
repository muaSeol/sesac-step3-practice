// 쇼핑몰 화면입니다. 상품, 내 주문, 상담 탭과 로그인을 보여 줍니다
"use client"; // 브라우저에서 실행하는 코드입니다. 버튼을 누르거나 값이 바뀌면 화면을 다시 그립니다

import { useEffect, useState } from "react";
import { Chat } from "@/components/chat";
import { Login } from "@/components/login";
import { Orders } from "@/components/orders";
import { Products } from "@/components/products";

const TABS = ["상품", "내 주문", "상담"];

export default function Home() {
  // useState: 화면이 기억하는 값과, 그 값을 바꾸는 함수를 만듭니다. 값이 바뀌면 화면이 다시 그려집니다
  const [tab, setTab] = useState("상품");
  const [name, setName] = useState<string | null>(null); // 로그인한 회원의 이름. 로그인하지 않았으면 null 입니다

  async function loadMe() {
    const response = await fetch("/api/me");
    setName(response.ok ? (await response.json()).name : null);
  }

  async function logOut() {
    await fetch("/api/login", { method: "DELETE" });
    setName(null);
    setTab("상품");
  }

  // useEffect: 화면을 처음 보여 준 뒤와 tab 이 바뀔 때마다 실행합니다. 로그인이 만료됐으면 로그인 칸이 다시 나옵니다
  useEffect(() => {
    loadMe();
  }, [tab]);

  return (
    <>
      <header>
        <h1>온라인 쇼핑몰</h1>
        <nav>
          {TABS.map((item) => (
            <button key={item} className={item === tab ? "tab on" : "tab"} onClick={() => setTab(item)}>
              {item}
            </button>
          ))}
        </nav>
        {name && (
          <div className="me">
            <span>{name} 님</span>
            <button onClick={logOut}>로그아웃</button>
          </div>
        )}
      </header>
      <main>
        {!name && <Login onLogin={loadMe} />}
        {tab === "상품" && <Products loggedIn={name !== null} />}
        {tab === "내 주문" && (name ? <Orders /> : <p className="notice">로그인하면 내 주문을 볼 수 있습니다.</p>)}
        {tab === "상담" && !name && <p className="notice">로그인하면 상담할 수 있습니다.</p>}
        {/* 다른 탭에서는 숨기기만 합니다. 상담으로 돌아오면 대화가 그대로 있습니다 */}
        {name && (
          <div hidden={tab !== "상담"}>
            <Chat />
          </div>
        )}
      </main>
    </>
  );
}
