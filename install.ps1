$ErrorActionPreference = "Stop"

if (-not (Get-Command npx -ErrorAction SilentlyContinue)) {
    throw "npx is required. Install Node.js/npm first."
}

$skillArgs = @(
    "skills", "add", "fanshi1234/research-paper-skills",
    "--global", "--agent", "codex",
    "--skill", "*", "--yes", "--copy"
)
& npx @skillArgs

if ($LASTEXITCODE -ne 0) {
    throw "Skill installation failed with exit code $LASTEXITCODE."
}
