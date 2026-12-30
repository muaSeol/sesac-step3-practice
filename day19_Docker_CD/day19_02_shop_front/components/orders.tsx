// 내 주문 탭입니다. 주문을 보고 취소합니다

import { useEffect, useState } from "react";

type Order = { order_number: number; product_name: string; quantity: number; status: string; created_at: string };

export function Orders() {
  const [orders, setOrders] = useState<Order[] | null>(null);
  const [message, setMessage] = useState("");

  async function load() {
    const response = await fetch("/api/orders");
    const body = await response.json();
    if (response.ok) {
      setOrders(body);
    } else {
      setMessage(body.detail);
    }
  }

  async function cancel(orderNumber: number) {
    const response = await fetch(`/api/orders/${orderNumber}/cancel`, { method: "POST" });
    setMessage(response.ok ? "주문을 취소했습니다." : (await response.json()).detail);
    load();
  }

  useEffect(() => {
    load();
  }, []);

  return (
    <section>
      {message && <p className="notice">{message}</p>}
      {orders?.length === 0 && <p className="notice">주문이 없습니다.</p>}
      <ul className="orders">
        {orders?.map((order) => (
          <li key={order.order_number}>
            <span className="chip">{order.status}</span>
            <strong>{order.product_name}</strong>
            <span>{order.quantity}개</span>
            <time>{order.created_at}</time>
            {order.status === "주문" && <button onClick={() => cancel(order.order_number)}>취소</button>}
          </li>
        ))}
      </ul>
    </section>
  );
}
