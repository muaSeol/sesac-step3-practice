// 상품 탭입니다. 분류와 쪽을 골라 상품을 보고 주문합니다

import { useEffect, useState } from "react";

type Product = { product_number: number; name: string; stock: number; image_url: string };
type ProductPage = { items: Product[]; page: number; total: number; total_pages: number };

const CATEGORIES = ["의자", "소파", "조명", "화분"];

export function Products({ loggedIn }: { loggedIn: boolean }) {
  const [category, setCategory] = useState("의자");
  const [page, setPage] = useState(1);
  const [products, setProducts] = useState<ProductPage | null>(null);
  const [message, setMessage] = useState("");
  const [ordering, setOrdering] = useState(false); // 주문을 보내는 동안 버튼을 막아 두 번 주문되지 않게 합니다

  async function load() {
    const response = await fetch(`/api/products?category=${category}&page=${page}`);
    const body = await response.json();
    if (response.ok) {
      setProducts(body);
    } else {
      setMessage(body.detail);
    }
  }

  async function order(product: Product) {
    setOrdering(true);
    const body = JSON.stringify({ product_number: product.product_number, quantity: 1 });
    const response = await fetch("/api/orders", { method: "POST", body });
    // 주문하지 못하면 백엔드가 detail 에 이유를 적어 보냅니다
    setMessage(response.ok ? `${product.name} 1개를 주문했습니다.` : (await response.json()).detail);
    await load(); // 바뀐 재고를 다시 받습니다
    setOrdering(false);
  }

  // 분류나 쪽이 바뀔 때마다 상품을 다시 받습니다
  useEffect(() => {
    setMessage("");
    load();
  }, [category, page]);

  return (
    <section>
      <div className="row">
        {CATEGORIES.map((item) => (
          <button
            key={item}
            className={item === category ? "chip on" : "chip"}
            onClick={() => {
              setCategory(item);
              setPage(1);
            }}
          >
            {item}
          </button>
        ))}
      </div>
      {message && <p className="notice">{message}</p>}
      {products && (
        <>
          <ul className="products">
            {products.items.map((product) => (
              <li key={product.product_number}>
                <img src={`/api${product.image_url}`} alt={product.name} />
                <strong>{product.name}</strong>
                <div className="row">
                  <span className="chip">{product.stock > 0 ? `재고 ${product.stock}개` : "품절"}</span>
                  <button className="primary" disabled={!loggedIn || ordering || product.stock === 0} onClick={() => order(product)}>
                    주문
                  </button>
                </div>
              </li>
            ))}
          </ul>
          <div className="row pages">
            <button disabled={page === 1} onClick={() => setPage(page - 1)}>
              이전
            </button>
            <span>
              {products.page} / {products.total_pages}쪽
            </span>
            <button disabled={page === products.total_pages} onClick={() => setPage(page + 1)}>
              다음
            </button>
          </div>
        </>
      )}
    </section>
  );
}
