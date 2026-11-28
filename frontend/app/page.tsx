import { Dashboard } from "@/components/Dashboard";
import { PortfolioProvider } from "@/components/PortfolioProvider";
import { PriceProvider } from "@/components/PriceProvider";

export default function Home() {
  return (
    <PriceProvider>
      <PortfolioProvider>
        <Dashboard />
      </PortfolioProvider>
    </PriceProvider>
  );
}
