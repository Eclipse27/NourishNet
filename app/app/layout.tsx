import { redirect } from 'next/navigation';
import { AppShell } from '@/components/AppShell';
import { RunProvider } from '@/components/RunProvider';
import { getSession } from '@/lib/serverSession';

export const dynamic = 'force-dynamic';

export default async function AppLayout({ children }: { children: React.ReactNode }) {
  const session = await getSession();
  if (!session) redirect('/signin');
  return (
    <RunProvider session={session}>
      <AppShell>{children}</AppShell>
    </RunProvider>
  );
}
