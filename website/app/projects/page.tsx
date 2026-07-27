import { getProfile } from "@/lib/profile";
import Link from "next/link";

function slugify(value: string) {
  return value
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/(^-|-$)/g, "")
    .slice(0, 80);
}

export default function ProjectsIndex() {
  const profile = getProfile();
  return (
    <main className="mx-auto max-w-4xl px-6 py-16">
      <Link href="/" className="text-sm text-moss underline">
        ← Home
      </Link>
      <h1 className="mt-6 font-display text-4xl text-moss">Projects</h1>
      <ul className="mt-8 space-y-4">
        {profile.projects.map((p) => (
          <li key={p.title}>
            <Link className="text-xl font-semibold underline decoration-ember" href={`/projects/${slugify(p.title)}`}>
              {p.title}
            </Link>
          </li>
        ))}
      </ul>
    </main>
  );
}
