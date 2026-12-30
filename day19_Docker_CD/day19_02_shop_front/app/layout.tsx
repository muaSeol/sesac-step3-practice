// 모든 페이지에 공통으로 쓰는 틀입니다. 페이지의 내용은 children 자리에 들어갑니다

import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = { title: "온라인 쇼핑몰" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko">
      <body>{children}</body>
    </html>
  );
}
