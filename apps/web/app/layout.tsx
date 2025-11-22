import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI Hosting Platform",
  description: "Deploy your apps with AI",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

