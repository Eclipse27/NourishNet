import { ShowcaseFooter, ShowcaseHeader } from '@/components/ShowcaseHeader';

export default function ShowcaseLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen bg-paper">
      <ShowcaseHeader />
      <main id="main">{children}</main>
      <ShowcaseFooter />
    </div>
  );
}
