import { Hero } from "@/components/hero/Hero";
import { HowItWorks } from "@/components/home/HowItWorks";
import { TechnicalConsole } from "@/components/home/TechnicalConsole";

export default function HomePage() {
  return (
    <div className="flex flex-col gap-8 pb-16">
      <Hero />
      <HowItWorks />
      <TechnicalConsole />
    </div>
  );
}
