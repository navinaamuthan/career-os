# Portfolio website

Next.js 14 (App Router) + Tailwind + TypeScript.

Content is **JSON-driven** from Career OS:

```bash
# From repo root
career-os portfolio sync
cd website && npm run dev
```

`content/profile.json` is generated from `profile/master_profile.yaml`. Do not hardcode biography in components.

## Deploy

Connect the `website/` directory to Vercel (or run from monorepo with root override). Pushing after `portfolio sync` publishes updated content.
