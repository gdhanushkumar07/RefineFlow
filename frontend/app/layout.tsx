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
    <html lang="en" className="dark">
      <body className="bg-bg-base text-text-primary min-h-screen flex flex-col antialiased selection:bg-accent-cyan/20 selection:text-accent-cyan">
        <Navbar />
        <div className="flex-1 flex flex-col">{children}</div>
        <Footer />
      </body>
    </html>
  );
}
