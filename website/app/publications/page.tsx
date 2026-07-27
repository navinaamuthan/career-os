import { getProfile } from "@/lib/profile";
import Link from "next/link";

export default function PublicationsPage() {
  const profile = getProfile();
  return (
    <main className="mx-auto max-w-4xl px-6 py-16">
      <Link href="/" className="text-sm text-moss underline">
        ← Home
      </Link>
      <h1 className="mt-6 font-display text-4xl text-moss">Publications</h1>
      <ul className="mt-8 space-y-6">
        {profile.research.map((r) => (
          <li key={r.citation} className="leading-relaxed">
            <span className="text-xs uppercase tracking-wide text-ember">{r.kind}</span>
            <p className="mt-1">{r.citation}</p>
            {r.url ? (
              <a className="text-sm underline" href={r.url}>
                Link
              </a>
            ) : null}
          </li>
        ))}
      </ul>
    </main>
  );
}
