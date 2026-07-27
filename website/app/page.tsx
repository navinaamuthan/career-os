import { getProfile } from "@/lib/profile";

function fmtDate(value?: string | null) {
  if (!value) return "Present";
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return value;
  return d.toLocaleDateString("en-US", { month: "short", year: "numeric" });
}

export default function HomePage() {
  const profile = getProfile();
  const p = profile.personal;

  return (
    <main>
      <header className="relative min-h-[100svh] overflow-hidden bg-gradient-to-br from-mist via-sand to-[#d9e4dc]">
        <div
          className="pointer-events-none absolute inset-0 opacity-40"
          style={{
            backgroundImage:
              "radial-gradient(circle at 20% 20%, rgba(47,93,80,0.25), transparent 40%), radial-gradient(circle at 80% 10%, rgba(196,92,38,0.18), transparent 35%), linear-gradient(120deg, transparent 0%, rgba(18,32,26,0.04) 100%)",
          }}
        />
        <div className="relative mx-auto flex min-h-[100svh] max-w-5xl flex-col justify-end px-6 pb-16 pt-10">
          <p className="fade-up font-display text-4xl font-bold tracking-tight text-moss sm:text-6xl md:text-7xl">
            {p.full_name}
          </p>
          <div className="draw-line mt-4 h-[2px] origin-left bg-ember" />
          <p className="fade-up-delay mt-6 max-w-2xl text-lg text-ink/80 sm:text-xl">
            Mechanical engineer focused on energy systems, simulation, and industrial
            optimization.
          </p>
          <div className="fade-up-delay mt-8 flex flex-wrap gap-4 text-sm font-semibold">
            <a className="underline decoration-ember underline-offset-4" href={`mailto:${p.email}`}>
              {p.email}
            </a>
            <a className="underline decoration-ember underline-offset-4" href="/projects">
              Projects
            </a>
            <a className="underline decoration-ember underline-offset-4" href="/publications">
              Publications
            </a>
            {p.linkedin ? (
              <a className="underline decoration-ember underline-offset-4" href={p.linkedin}>
                LinkedIn
              </a>
            ) : null}
            {p.github ? (
              <a className="underline decoration-ember underline-offset-4" href={p.github}>
                GitHub
              </a>
            ) : null}
          </div>
        </div>
      </header>

      <section className="mx-auto max-w-5xl px-6 py-20">
        <h2 className="font-display text-3xl text-moss">About</h2>
        <p className="mt-4 max-w-3xl text-lg leading-relaxed text-ink/85">{profile.objective}</p>
        <p className="mt-4 text-sm text-ink/60">
          {p.location} · {p.visa_status}
        </p>
      </section>

      <section className="bg-mist/60 py-20">
        <div className="mx-auto max-w-5xl px-6">
          <h2 className="font-display text-3xl text-moss">Experience</h2>
          <div className="mt-8 space-y-10">
            {profile.experience.map((exp) => (
              <article key={`${exp.company}-${exp.role}`}>
                <h3 className="text-xl font-semibold">
                  {exp.role} · {exp.company}
                </h3>
                <p className="text-sm text-ink/60">
                  {fmtDate(exp.start_date)} – {exp.is_current ? "Present" : fmtDate(exp.end_date)}
                  {exp.location ? ` · ${exp.location}` : ""}
                </p>
                <ul className="mt-3 list-disc space-y-2 pl-5">
                  {(exp.achievements.length ? exp.achievements : exp.responsibilities).map((b) => (
                    <li key={b}>{b}</li>
                  ))}
                </ul>
              </article>
            ))}
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-5xl px-6 py-20">
        <h2 className="font-display text-3xl text-moss">Projects</h2>
        <div className="mt-8 space-y-10">
          {profile.projects.map((proj) => (
            <article key={proj.title}>
              <h3 className="text-xl font-semibold">{proj.title}</h3>
              <p className="text-sm text-ink/60">
                {proj.organization}
                {proj.start_date ? ` · ${fmtDate(proj.start_date)} – ${fmtDate(proj.end_date)}` : ""}
              </p>
              {proj.problem ? <p className="mt-2">{proj.problem}</p> : null}
              <ul className="mt-3 list-disc space-y-2 pl-5">
                {proj.results.map((r) => (
                  <li key={r}>{r}</li>
                ))}
              </ul>
            </article>
          ))}
        </div>
      </section>

      <section className="bg-ink py-20 text-sand">
        <div className="mx-auto max-w-5xl px-6">
          <h2 className="font-display text-3xl text-mist">Skills & Research</h2>
          <div className="mt-8 grid gap-8 md:grid-cols-2">
            <div>
              <h3 className="font-semibold text-ember">Technical</h3>
              <p className="mt-2 text-sand/85">
                {[
                  ...profile.skills.cad,
                  ...profile.skills.simulation,
                  ...profile.skills.programming,
                  ...profile.skills.engineering_software,
                ].join(" · ")}
              </p>
            </div>
            <div>
              <h3 className="font-semibold text-ember">Publications</h3>
              <ul className="mt-2 space-y-3 text-sm text-sand/85">
                {profile.research.map((r) => (
                  <li key={r.citation}>{r.citation}</li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-5xl px-6 py-20">
        <h2 className="font-display text-3xl text-moss">Education</h2>
        <div className="mt-8 space-y-6">
          {profile.education.map((edu) => (
            <article key={edu.institution + edu.degree}>
              <h3 className="text-xl font-semibold">
                {edu.degree}
                {edu.field ? `, ${edu.field}` : ""}
              </h3>
              <p>
                {edu.institution}
                {edu.gpa ? ` · GPA ${edu.gpa}` : ""}
              </p>
              <p className="text-sm text-ink/60">
                {fmtDate(edu.start_date)} – {fmtDate(edu.end_date)}
                {edu.location ? ` · ${edu.location}` : ""}
              </p>
            </article>
          ))}
        </div>
      </section>

      <footer className="border-t border-ink/10 px-6 py-10 text-center text-sm text-ink/50">
        Content driven by Career OS master profile · {p.full_name}
      </footer>
    </main>
  );
}
