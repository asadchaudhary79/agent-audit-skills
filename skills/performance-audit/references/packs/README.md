# Stack packs

Extra, stack-specific checks. Load a pack only when `recon.json` lists its stack (or you can see the
stack in the code). Each item names the check, why it matters, and where to look. Findings from
packs use the normal finding IDs and format. Packs never replace the main checklists; they add
depth where generic checks are blind.

| Pack | Load when `stacks` contains |
|---|---|
| `nextjs.md` | `nextjs` |
| `supabase.md` | `supabase` |
| `stripe.md` | `stripe` (always together with the payments checklist) |
| `prisma.md` | `prisma` |
| `django.md` | `django` |
| `fastapi.md` | `fastapi` or `flask` |
| `expo.md` | `expo` or `react-native` |
| `express.md` | `express` or `nestjs` |
| `mongodb.md` | `mongodb` |

Version-specific advisories change often. Treat the CVEs named in packs as examples and confirm
current fixed versions from the vendor advisory or `prescan.py --allow-network` (with the user's OK).
