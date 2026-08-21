import { Hero } from "@/components/hero/Hero";
import { HowItWorks } from "@/components/home/HowItWorks";

export default function HomePage() {
  return (
    <div className="flex flex-col gap-12">
      <Hero />
      <HowItWorks />
    </div>
  );
}
