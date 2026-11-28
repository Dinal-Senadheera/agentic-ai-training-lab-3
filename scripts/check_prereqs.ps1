# Checks the SDD and BMAD lab prerequisites on Windows. Run: powershell -ExecutionPolicy Bypass -File scripts\check_prereqs.ps1
$ok = $true
function Check($name, $cmd, $hint) {
    try { $v = (& $cmd[0] $cmd[1..($cmd.Length-1)] 2>&1 | Select-Object -First 1); Write-Host ("[ OK ] {0,-12} {1}" -f $name, $v) }
    catch { Write-Host ("[MISS] {0,-12} {1}" -f $name, $hint); $script:ok = $false }
}
Check "git"     @("git", "--version")     "Install Git for Windows: https://git-scm.com/download/win"
Check "uv"      @("uv", "--version")      "Install uv: powershell -ExecutionPolicy ByPass -c ""irm https://astral.sh/uv/install.ps1 | iex"""
Check "python"  @("uv", "run", "--python", "3.11", "--no-project", "python", "--version") "uv could not provide Python 3.11+"
Check "pytest"  @("uv", "run", "--with", "pytest", "--no-project", "pytest", "--version") "uv could not run pytest"
Check "claude"  @("claude", "--version")  "Install Claude Code, then run 'claude' and sign in with your Claude Pro account"
if ($ok) { Write-Host "All prerequisites found." } else { Write-Host "Fix the [MISS] lines before the lab."; exit 1 }
