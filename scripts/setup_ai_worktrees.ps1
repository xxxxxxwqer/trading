<#
.SYNOPSIS
Creates isolated sibling git worktrees for Kiro CLI and Claude Code so all 3 AIs can work
in parallel without ever colliding on HEAD or dirtying C:\trading\ai-trading-arena.

.EXAMPLE
powershell -ExecutionPolicy Bypass -File C:\trading\ai-trading-arena\scripts\setup_ai_worktrees.ps1
#>

param(
    [string]$MainRepo = "C:\trading\ai-trading-arena",
    [string]$KiroDir = "C:\trading\ai-trading-arena-kiro",
    [string]$ClaudeDir = "C:\trading\ai-trading-arena-claude",
    [string]$BaseRef = "chore/three-ai-setup"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $MainRepo)) {
    throw "Main repo not found: $MainRepo"
}

function Ensure-Worktree([string]$Dir, [string]$Branch, [string]$StartRef) {
    if (Test-Path $Dir) {
        Write-Host "[SKIP] Worktree already exists: $Dir" -ForegroundColor Yellow
        return
    }
    $exists = git -C $MainRepo branch --list $Branch
    if ($exists) {
        git -C $MainRepo worktree add $Dir $Branch
    } else {
        git -C $MainRepo worktree add -b $Branch $Dir $StartRef
    }
    Write-Host "[OK] Created worktree $Dir on branch $Branch" -ForegroundColor Green
}

Ensure-Worktree -Dir $KiroDir -Branch "verify/kiro-cleanroom-track2" -StartRef $BaseRef
Ensure-Worktree -Dir $ClaudeDir -Branch "audit/claude-workspace" -StartRef "main"

Write-Host "`nActive git worktrees:" -ForegroundColor Cyan
git -C $MainRepo worktree list
