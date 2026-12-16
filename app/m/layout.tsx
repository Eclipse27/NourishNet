import { redirect } from 'next/navigation';
import { RunProvider } from '@/components/RunProvider';
import { getSession } from '@/lib/serverSession';

export const dynamic = 'force-dynamic';

export default async function MobileLayout({ children }: { children: React.ReactNode }) {
  const session = await getSession();
  if (!session) redirect('/signin');
  return (
    <RunProvider session={session}>
      <div className="min-h-screen bg-[#E9EAE5] md:py-8">
        <main id="main" className="mx-auto max-w-[430px] min-h-screen md:min-h-[844px] bg-paper md:border md:border-ink">{children}</main>
      </div>
    </RunProvider>
  );
}
