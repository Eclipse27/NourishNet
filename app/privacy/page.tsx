import type { Metadata } from 'next';
import { AuthFrame } from '@/components/AuthFrame';

export const metadata: Metadata = { title: 'Privacy' };

export default function Privacy() {
  return (
    <AuthFrame>
      <article className="max-w-[760px] text-[16px] leading-relaxed">
        <div className="sec">§ Privacy notice</div>
        <h1 className="mt-2 text-[32px] font-semibold tracking-tight">What NourishNet stores and why</h1>
        <h2 className="font-semibold mt-6">What we store</h2>
        <ul className="list-disc pl-5 mt-2">
          <li>Account: name, email, optional phone, role, a salted PBKDF2 hash of your password (never the password itself), sign-in time.</li>
          <li>Sites: kitchen or organisation name, area, map coordinates, capacities and accepted food types.</li>
          <li>Operations: food lots you post (type, kg, preparation time, temperature), allocation and route plans, and a hash-chained record of each hand-off (who scanned it and when).</li>
        </ul>
        <h2 className="font-semibold mt-6">Why</h2>
        <p className="mt-2">Only to coordinate food rescue: predicting shelf life, sharing food fairly between NGOs, routing vans and keeping a verifiable chain of custody. We do not sell data or use it for advertising.</p>
        <h2 className="font-semibold mt-6">Who can see it</h2>
        <p className="mt-2">Dispatchers and administrators see operational data and contact details needed to verify registrations. Drivers see only their own route; donors and NGOs see only their own lots and deliveries.</p>
        <h2 className="font-semibold mt-6">Where it is kept</h2>
        <p className="mt-2">In a PostgreSQL database run by the NourishNet operators. Sessions use a secure, http-only cookie. The map uses OpenStreetMap tiles, so your browser requests map images from openstreetmap.org.</p>
        <h2 className="font-semibold mt-6">Your choices</h2>
        <p className="mt-2">Ask an administrator to correct or deactivate your account. Custody records of completed hand-offs are kept for traceability of food safety.</p>
        <p className="cap mt-8">NourishNet is a student research project of SRM Institute of Science and Technology. Operators deploying it for real use should adapt this notice to the applicable law.</p>
      </article>
    </AuthFrame>
  );
}
