import { redirect } from 'next/navigation';
import { AuthFrame } from '@/components/AuthFrame';
import { getSession } from '@/lib/serverSession';
import { AccountForm } from './AccountForm';

export const dynamic = 'force-dynamic';

export default async function AccountPage({ searchParams }: { searchParams: { first?: string } }) {
  const session = await getSession();
  if (!session || session.mode !== 'live') redirect('/signin');
  return (
    <AuthFrame>
      <div className="max-w-[620px]">
        <div className="sec">§ Account</div>
        <h1 className="mt-2 text-[32px] font-semibold tracking-tight">{session.name}</h1>
        <dl className="mono text-[13px] grid grid-cols-[110px_1fr] gap-y-1 mt-3">
          <dt className="text-faint">email</dt><dd className="m-0">{session.email}</dd>
          <dt className="text-faint">role</dt><dd className="m-0">{session.role}</dd>
          {session.donor_id && <><dt className="text-faint">site</dt><dd className="m-0">{session.donor_id}</dd></>}
          {session.ngo_id && <><dt className="text-faint">organisation</dt><dd className="m-0">{session.ngo_id}</dd></>}
          {session.vehicle_id && <><dt className="text-faint">van</dt><dd className="m-0">{session.vehicle_id}</dd></>}
        </dl>
        {(searchParams.first || session.mustChangePassword) && (
          <p className="tag tag-urgent !whitespace-normal mt-5">You signed in with a temporary password. Choose your own password to continue.</p>
        )}
        <AccountForm forced={!!session.mustChangePassword} />
      </div>
    </AuthFrame>
  );
}
