import { Dashboard } from "@/components/Dashboard";
import { PriceProvider } from "@/components/PriceProvider";

export default function Home() {
  return (
    <PriceProvider>
      <Dashboard />
    </PriceProvider>
  );
}
