import Calculator from '@/components/Calculator';
import Catalog from '@/components/Catalog';
import { LeadProvider } from '@/components/Lead';
import { Contacts, DemoBar, Footer, Header, Hero, Why } from '@/components/Sections';
import StatusCheck from '@/components/StatusCheck';
import TradeIn from '@/components/TradeIn';

export default function Home() {
  return (
    <LeadProvider>
      <Header />
      <main>
        <Hero />
        <Calculator />
        <TradeIn />
        <Catalog />
        <Why />
        <StatusCheck />
        <Contacts />
      </main>
      <Footer />
      <DemoBar />
    </LeadProvider>
  );
}
