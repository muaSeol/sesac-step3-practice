// 상담 탭입니다. 백엔드가 SSE 로 보내는 안내와 답을 받는 대로 화면에 보여 줍니다
// 배우는 것: 응답이 끝나기를 기다리지 않고 SSE 이벤트를 하나씩 읽기

import { useState } from "react";

type Message = { role: "user" | "assistant"; text: string };

// 모델이 **글** 로 표시한 부분을 굵은 글씨로 바꿉니다
function showText(text: string) {
  return text.split("**").map((part, index) => (index % 2 === 1 ? <strong key={index}>{part}</strong> : part));
}

// ---------- SSE 이벤트 읽기 ----------
// 이벤트 하나는 "event: 이름" 줄과 "data: 내용" 줄이고, 이벤트 사이에는 빈 줄이 있습니다
// async function*: 값을 하나씩 yield 로 돌려주는 함수입니다. 받는 쪽은 for await 로 다음 값을 기다리며 차례로 읽습니다
async function* readEvents(response: Response) {
  const reader = response.body!.getReader();
  const decoder = new TextDecoder(); // 받은 바이트를 글자로 바꿉니다
  let buffer = ""; // 이벤트 하나가 다 올 때까지 모아 두는 글
  while (true) {
    const { value, done } = await reader.read(); // 다음에 도착한 조각을 받습니다
    if (done) return;
    buffer += decoder.decode(value, { stream: true });
    const events = buffer.split("\n\n"); // 빈 줄을 기준으로 이벤트를 나눕니다
    buffer = events.pop() ?? ""; // 마지막 것은 아직 덜 왔을 수 있으므로 남겨 둡니다
    for (const event of events) {
      const name = event.match(/^event: (.*)$/m)?.[1];
      const data = event.match(/^data: (.*)$/m)?.[1];
      if (name && data) yield { name, data: JSON.parse(data) };
    }
  }
}

export function Chat() {
  const [conversationId, setConversationId] = useState(() => crypto.randomUUID()); // 대화를 구분하는 이름
  const [messages, setMessages] = useState<Message[]>([]); // 끝난 질문과 답
  const [steps, setSteps] = useState<string[]>([]); // 지금 하는 일의 안내
  const [answer, setAnswer] = useState(""); // 받고 있는 답
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  // ---------- 질문을 보내고 답을 받는 대로 보여 주기 ----------
  async function ask(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const question = String(new FormData(form).get("question")).trim();
    if (!question) return;
    form.reset();
    setMessages((old) => [...old, { role: "user", text: question }]);
    setSteps([]);
    setAnswer("");
    setError("");
    setBusy(true);

    let text = "";
    let problem = "답을 끝까지 받지 못했습니다. 다시 질문해 주십시오."; // done 이벤트를 받으면 지웁니다
    try {
      const response = await fetch("/api/chat/stream", {
        method: "POST",
        body: JSON.stringify({ question, conversation_id: conversationId }),
      });
      if (response.ok) {
        for await (const { name, data } of readEvents(response)) {
          if (name === "status") setSteps((old) => [...old, data.text]); // 지금 하는 일
          if (name === "token") setAnswer((text += data.text)); // 답의 다음 글자를 이어 붙입니다
          if (name === "done") problem = "";
        }
      } else {
        problem = (await response.json()).detail; // 요청을 거절한 이유
      }
    } catch {
      // 답을 받는 도중에 연결이 끊기면 여기로 옵니다. 화면에 오류 안내를 보여 줍니다
    }
    if (!problem) setMessages((old) => [...old, { role: "assistant", text }]);
    setError(problem);
    setAnswer("");
    setBusy(false);
  }

  function startConversation() {
    setConversationId(crypto.randomUUID());
    setMessages([]);
    setSteps([]);
    setError("");
  }

  return (
    <section className="chat">
      <div className="messages">
        {messages.length === 0 && <p className="notice">상품이나 내 주문에 대해 질문합니다. 예: 재고가 있는 조명을 추천해 줘</p>}
        {messages.map((message, index) => (
          <p key={index} className={message.role}>
            {showText(message.text)}
          </p>
        ))}
        {busy && (
          <ul className="steps">
            {steps.map((step) => (
              <li key={step}>{step}</li>
            ))}
          </ul>
        )}
        {answer && <p className="assistant">{showText(answer)}</p>}
        {error && <p className="notice">{error}</p>}
      </div>
      <form className="row" onSubmit={ask}>
        <input name="question" placeholder="질문을 입력합니다" maxLength={200} autoComplete="off" />
        <button className="primary" disabled={busy}>
          보내기
        </button>
        <button type="button" onClick={startConversation} disabled={busy}>
          새 대화
        </button>
      </form>
    </section>
  );
}
