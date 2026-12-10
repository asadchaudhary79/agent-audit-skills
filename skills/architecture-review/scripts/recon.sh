#!/usr/bin/env bash
# recon.sh — read-only project reconnaissance for audit skills.
# Usage: bash recon.sh [project_dir]   (default: current directory)
# Prints facts to stdout. Never prints the contents of env/secret files — key NAMES only.
# Safe: no network calls, no writes, no installs.

set -u
DIR="${1:-.}"
cd "$DIR" 2>/dev/null || { echo "recon: cannot cd into $DIR" >&2; exit 1; }

hr() { printf '\n## %s\n' "$1"; }
have() { command -v "$1" >/dev/null 2>&1; }

echo "# Recon report"
echo "- Directory: $(pwd)"
echo "- Generated: $(date -u +%Y-%m-%dT%H:%M:%SZ)"

hr "Git"
if have git && git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "- Branch: $(git rev-parse --abbrev-ref HEAD 2>/dev/null)"
  echo "- Commit: $(git rev-parse --short HEAD 2>/dev/null)"
  echo "- Default remote branch: $(git symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null || echo unknown)"
  echo "- First commit: $(git log --reverse --format=%ad --date=short 2>/dev/null | head -1)"
  echo "- Last commit: $(git log -1 --format=%ad --date=short 2>/dev/null)"
  echo "- Commit count: $(git rev-list --count HEAD 2>/dev/null)"
  echo "- Contributors (last 90 days, count): $(git log --since=90.days --format=%ae 2>/dev/null | sort -u | wc -l | tr -d ' ')"
  echo "- Branches (local+remote): $(git branch -a 2>/dev/null | wc -l | tr -d ' ')"
  echo "- Tags: $(git tag 2>/dev/null | wc -l | tr -d ' ')"
  [ -f .gitmodules ] && echo "- Submodules: yes (.gitmodules present)"
  [ -f .gitattributes ] && grep -q "filter=lfs" .gitattributes 2>/dev/null && echo "- Git LFS: yes"
  echo "- Uncommitted changes: $(git status --porcelain 2>/dev/null | wc -l | tr -d ' ') files"
else
  echo "- Not a git repository (history checks will be N/A)"
fi

hr "Size (lines of code)"
if have tokei; then tokei --compact 2>/dev/null | head -40
elif have scc; then scc --no-cocomo 2>/dev/null | head -40
elif have cloc; then cloc --quiet --exclude-dir=node_modules,.git,dist,build,.next,vendor,coverage . 2>/dev/null | head -40
else
  echo "(tokei/scc/cloc not installed — rough count by extension)"
  find . -type f \( -path ./node_modules -o -path ./.git -o -path ./dist -o -path ./build -o -path ./.next -o -path ./vendor \) -prune -o -type f -print 2>/dev/null \
    | grep -E '\.(ts|tsx|js|jsx|mjs|py|go|rb|php|java|kt|swift|rs|cs|dart|vue|svelte|sql)$' \
    | sed -E 's/.*\.([a-z]+)$/\1/' | sort | uniq -c | sort -rn
fi

hr "Manifests and lockfiles"
for f in package.json pnpm-lock.yaml package-lock.json yarn.lock bun.lockb bun.lock pnpm-workspace.yaml turbo.json nx.json \
         requirements.txt pyproject.toml poetry.lock uv.lock Pipfile Pipfile.lock \
         go.mod Cargo.toml Cargo.lock Gemfile Gemfile.lock composer.json composer.lock \
         pom.xml build.gradle build.gradle.kts pubspec.yaml Podfile .nvmrc .node-version .python-version .tool-versions; do
  [ -e "$f" ] && echo "- $f"
done
nested=$(find . -name package.json -not -path '*/node_modules/*' -not -path './package.json' 2>/dev/null | head -30)
[ -n "$nested" ] && { echo "- Nested package.json (monorepo?):"; echo "$nested" | sed 's/^/  - /'; }

hr "Framework / platform hints"
for f in next.config.js next.config.mjs next.config.ts nuxt.config.ts vite.config.ts vite.config.js astro.config.mjs \
         svelte.config.js angular.json remix.config.js app.json expo.json manage.py artisan config/application.rb \
         prisma/schema.prisma drizzle.config.ts supabase/config.toml firebase.json firestore.rules \
         Dockerfile docker-compose.yml docker-compose.yaml compose.yaml vercel.json netlify.toml fly.toml render.yaml \
         serverless.yml wrangler.toml Procfile k8s helm terraform .github/workflows .gitlab-ci.yml bitbucket-pipelines.yml; do
  [ -e "$f" ] && echo "- $f"
done
[ -d supabase/migrations ] && echo "- supabase/migrations: $(ls supabase/migrations | wc -l | tr -d ' ') files"
[ -d prisma/migrations ] && echo "- prisma/migrations: $(ls prisma/migrations | wc -l | tr -d ' ') entries"
[ -d migrations ] && echo "- migrations/: $(ls migrations | wc -l | tr -d ' ') entries"

hr "Env / secret-like files (names and KEY NAMES only, never values)"
find . \( -path ./node_modules -o -path ./.git \) -prune -o -type f \
  \( -name '.env' -o -name '.env.*' -o -name '*.env' -o -name '*.pem' -o -name '*.key' -o -name '*.p12' \
     -o -name 'serviceAccount*.json' -o -name '*credentials*.json' -o -name '.npmrc' \) -print 2>/dev/null | while read -r f; do
  ignored="unknown"
  if have git && git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    if git check-ignore -q "$f" 2>/dev/null; then ignored="ignored"; else ignored="NOT IGNORED"; fi
    tracked=$(git ls-files --error-unmatch "$f" >/dev/null 2>&1 && echo "TRACKED" || echo "untracked")
    inhist=$(git log --all --format=%h -- "$f" 2>/dev/null | head -1)
    [ -n "$inhist" ] && inhist="in history (e.g. $inhist)" || inhist="not in history"
  else tracked="?"; inhist="?"; fi
  echo "- $f — $ignored, $tracked, $inhist"
  case "$f" in
    *.env|*.env.*|*/.env|./.env*)
      keys=$(grep -E '^[[:space:]]*(export[[:space:]]+)?[A-Za-z_][A-Za-z0-9_]*=' "$f" 2>/dev/null \
             | sed -E 's/^[[:space:]]*(export[[:space:]]+)?([A-Za-z_][A-Za-z0-9_]*)=.*/\2/' | sort -u | tr '\n' ' ')
      [ -n "$keys" ] && echo "  - keys: $keys" ;;
  esac
done

hr "Client-exposed env var names referenced in code"
if have rg; then
  rg -o --no-filename -g '!node_modules' -g '!.git' -g '!dist' -g '!.next' \
     '\b(NEXT_PUBLIC|VITE|REACT_APP|EXPO_PUBLIC|PUBLIC|NUXT_PUBLIC)_[A-Z0-9_]+' . 2>/dev/null | sort -u | head -60
else
  grep -rhoE --exclude-dir=node_modules --exclude-dir=.git --exclude-dir=dist --exclude-dir=.next \
     '\b(NEXT_PUBLIC|VITE|REACT_APP|EXPO_PUBLIC|PUBLIC|NUXT_PUBLIC)_[A-Z0-9_]+' . 2>/dev/null | sort -u | head -60
fi

hr "Likely entry points (route/API files)"
find . \( -path ./node_modules -o -path ./.git -o -path ./.next -o -path ./dist \) -prune -o -type f \
  \( -path '*/app/api/*' -o -path '*/pages/api/*' -o -name 'route.ts' -o -name 'route.js' -o -name '*.controller.ts' \
     -o -name 'routes.py' -o -name 'urls.py' -o -name 'views.py' -o -path '*/routes/*' -o -path '*/functions/*' \
     -o -name 'actions.ts' -o -path '*/webhooks/*' -o -name 'middleware.ts' \) -print 2>/dev/null | head -150
echo
echo "Server actions ('use server') files: $( (rg -l --no-messages "^['\"]use server['\"]" -g '!node_modules' . 2>/dev/null || grep -rl --exclude-dir=node_modules "use server" . 2>/dev/null) | wc -l | tr -d ' ')"

hr "Payment / money signals"
pat='stripe|paypal|paddle|razorpay|braintree|adyen|lemonsqueezy|checkout|payment_intent|idempotency|webhook|refund|payout|wallet|invoice'
if have rg; then rg -il --no-messages -g '!node_modules' -g '!.git' -g '!*.lock' -g '!*lock.json' -e "$pat" . | head -40
else grep -rilE --exclude-dir=node_modules --exclude-dir=.git "$pat" . 2>/dev/null | head -40; fi

hr "Largest source files"
find . \( -path ./node_modules -o -path ./.git -o -path ./.next -o -path ./dist -o -path ./build -o -path ./vendor \) -prune -o -type f \
  \( -name '*.ts' -o -name '*.tsx' -o -name '*.js' -o -name '*.jsx' -o -name '*.py' -o -name '*.go' -o -name '*.rb' -o -name '*.php' -o -name '*.java' -o -name '*.kt' -o -name '*.swift' -o -name '*.rs' -o -name '*.dart' -o -name '*.vue' \) \
  -print 2>/dev/null | xargs -r wc -l 2>/dev/null | grep -v ' total$' | sort -rn | head -15

hr "Most-changed files (last 12 months)"
if have git && git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git log --since=12.months --name-only --format= 2>/dev/null | grep -v '^$' | grep -vE 'lock|\.lock$' | sort | uniq -c | sort -rn | head -15
fi

hr "Markers"
for m in TODO FIXME HACK XXX; do
  c=$( (rg -c --no-messages -g '!node_modules' -g '!.git' "\b$m\b" . 2>/dev/null || grep -rc --exclude-dir=node_modules --exclude-dir=.git "\b$m\b" . 2>/dev/null) | awk -F: '{s+=$NF} END {print s+0}')
  echo "- $m: $c"
done
ts_ignore=$( (rg -c --no-messages -g '!node_modules' '@ts-ignore|@ts-expect-error' . 2>/dev/null) | awk -F: '{s+=$NF} END {print s+0}')
any_count=$( (rg -c --no-messages -g '!node_modules' -g '*.ts' -g '*.tsx' ':\s*any\b|as any\b|<any>' . 2>/dev/null) | awk -F: '{s+=$NF} END {print s+0}')
eslint_dis=$( (rg -c --no-messages -g '!node_modules' 'eslint-disable' . 2>/dev/null) | awk -F: '{s+=$NF} END {print s+0}')
echo "- @ts-ignore/@ts-expect-error: $ts_ignore"
echo "- explicit any (approx): $any_count"
echo "- eslint-disable: $eslint_dis"

hr "Docs present"
for f in README.md CLAUDE.md AGENTS.md CONTRIBUTING.md CHANGELOG.md SECURITY.md docs .env.example .env.sample; do
  [ -e "$f" ] && echo "- $f"
done

echo
echo "_End of recon. Values of env/secret files were intentionally not printed._"
