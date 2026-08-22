import type { Metadata } from "next";
import "./globals.css";
import { Navbar } from "@/components/navigation/Navbar";
import { Footer } from "@/components/navigation/Footer";

export const metadata: Metadata = {
  title: "RefineIQ — Industrial Product Intelligence",
  description:
    "Transform incomplete industrial product data into standardized, evidence-backed and validated product intelligence ready for commerce.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="bg-[#F6F3EC] text-ink-body min-h-screen flex flex-col antialiased selection:bg-gold/20 selection:text-gold-dark">
        <Navbar />
        <main className="flex-1 flex flex-col pt-6">{children}</main>
        <Footer />
      </body>
    </html>
  );
}
