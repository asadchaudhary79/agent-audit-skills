# One-line installer for agent-audit-skills on Windows (PowerShell).
#
#   irm https://raw.githubusercontent.com/asadchaudhary79/agent-audit-skills/main/install.ps1 | iex
#
# To choose agents or skills, download first and pass parameters:
#   & ([scriptblock]::Create((irm https://raw.githubusercontent.com/asadchaudhary79/agent-audit-skills/main/install.ps1))) -Agent claude,cursor -Skill database-audit
#
# Agents: claude, codex, cursor, gemini, copilot, opencode, goose, agents, all
# Default: every agent whose home folder exists, plus ~/.agents/skills. -Project installs into the
# current folder instead of your home folder. Only copies files; does not run any skill code.

param(
  [string[]]$Agent = @(),
  [string[]]$Skill = @(),
  [switch]$Project,
  [string]$Ref = "main",
  [switch]$Uninstall
)

$ErrorActionPreference = "Stop"
$Repo = "asadchaudhary79/agent-audit-skills"
$H = $HOME
$CodexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $H ".codex" }

$Map = [ordered]@{
  claude   = @((Join-Path $H ".claude\skills"), ".claude\skills")
  codex    = @((Join-Path $CodexHome "skills"), ".agents\skills")
  cursor   = @((Join-Path $H ".cursor\skills"), ".cursor\skills")
  gemini   = @((Join-Path $H ".gemini\skills"), ".gemini\skills")
  copilot  = @((Join-Path $H ".copilot\skills"), ".github\skills")
  opencode = @((Join-Path $H ".config\opencode\skills"), ".opencode\skills")
  goose    = @((Join-Path $H ".config\goose\skills"), ".goose\skills")
  agents   = @((Join-Path $H ".agents\skills"), ".agents\skills")
}

if ($Agent.Count -eq 0) {
  if (Test-Path (Join-Path $H ".claude")) { $Agent += "claude" }
  if (Test-Path $CodexHome) { $Agent += "codex" }
  if (Test-Path (Join-Path $H ".cursor")) { $Agent += "cursor" }
  if (Test-Path (Join-Path $H ".gemini")) { $Agent += "gemini" }
  if (Test-Path (Join-Path $H ".copilot")) { $Agent += "copilot" }
  if (Test-Path (Join-Path $H ".config\opencode")) { $Agent += "opencode" }
  if (Test-Path (Join-Path $H ".config\goose")) { $Agent += "goose" }
  $Agent += "agents"
} elseif ($Agent -contains "all") { $Agent = @($Map.Keys) }

$AllSkills = @("project-audit","quick-project-scan","security-audit","database-audit","payment-idempotency-audit",
  "architecture-review","code-quality-audit","dependency-audit","devops-audit","compliance-gap-audit",
  "client-readiness-report","change-review","api-security-audit","threat-model","multi-tenant-isolation-audit",
  "agent-config-audit","ai-agent-security-audit","performance-audit","accessibility-audit","remediation-planner",
  "audit-to-proposal")
if ($Skill.Count -eq 0) { $Skill = $AllSkills }

$Tmp = Join-Path ([IO.Path]::GetTempPath()) ("aas-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $Tmp | Out-Null
try {
  if (-not $Uninstall) {
    Write-Host "-> Downloading $Repo@$Ref"
    $zip = Join-Path $Tmp "repo.zip"
    Invoke-WebRequest "https://github.com/$Repo/archive/refs/heads/$Ref.zip" -OutFile $zip -UseBasicParsing
    Expand-Archive $zip -DestinationPath $Tmp
    $Src = Join-Path (Get-ChildItem $Tmp -Directory | Select-Object -First 1).FullName "skills"
  }
  foreach ($a in $Agent) {
    if (-not $Map.Contains($a)) { throw "Unknown agent: $a" }
    $target = if ($Project) { Join-Path (Get-Location) $Map[$a][1] } else { $Map[$a][0] }
    foreach ($s in $Skill) {
      $dest = Join-Path $target $s
      if (Test-Path $dest) { Remove-Item $dest -Recurse -Force }
      if (-not $Uninstall) {
        $from = Join-Path $Src $s
        if (-not (Test-Path $from)) { throw "Unknown skill: $s" }
        New-Item -ItemType Directory -Path $target -Force | Out-Null
        Copy-Item $from $dest -Recurse
      }
    }
    if ($Uninstall) { Write-Host "OK removed $($Skill.Count) skills from $target ($a)" }
    else { Write-Host "OK installed $($Skill.Count) skills into $target ($a)" }
  }
  if (-not $Uninstall) { Write-Host 'Done. Restart your agent, then ask e.g. "Run a full project audit".' }
} finally { Remove-Item $Tmp -Recurse -Force -ErrorAction SilentlyContinue }
