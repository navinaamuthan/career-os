import { getProfile } from "@/lib/profile";
import Link from "next/link";
import { notFound } from "next/navigation";

function slugify(value: string) {
  return value
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/(^-|-$)/g, "")
    .slice(0, 80);
}

export function generateStaticParams() {
  const profile = getProfile();
  return profile.projects.map((p) => ({ slug: slugify(p.title) }));
}

export default function ProjectPage({ params }: { params: { slug: string } }) {
  const profile = getProfile();
  const project = profile.projects.find((p) => slugify(p.title) === params.slug);
  if (!project) notFound();

  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <Link href="/projects" className="text-sm text-moss underline">
        ← Projects
      </Link>
      <h1 className="mt-6 font-display text-4xl text-moss">{project.title}</h1>
      <p className="mt-2 text-ink/60">
        {project.organization}
        {project.start_date ? ` · ${project.start_date} – ${project.end_date || ""}` : ""}
      </p>
      {project.problem ? <p className="mt-6 text-lg">{project.problem}</p> : null}
      <h2 className="mt-8 text-xl font-semibold">Results</h2>
      <ul className="mt-3 list-disc space-y-2 pl-5">
        {project.results.map((r) => (
          <li key={r}>{r}</li>
        ))}
      </ul>
      <h2 className="mt-8 text-xl font-semibold">Methods</h2>
      <ul className="mt-3 list-disc space-y-2 pl-5">
        {project.methods.map((m) => (
          <li key={m}>{m}</li>
        ))}
      </ul>
      <p className="mt-8 text-sm text-ink/60">Tech: {project.technologies.join(" · ")}</p>
    </main>
  );
}
