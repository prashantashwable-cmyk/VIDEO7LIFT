# AIEC Elevator OS film — Windows workstation setup (blueprint §7).
# Run in PowerShell from the repository root:
#     powershell -ExecutionPolicy Bypass -File aiec\tools\setup_project.ps1 [-Root D:\AIEC_MOVIE] [-WithComfyUI] [-WithIndicF5]
# Prerequisites (install first): Blender 5.2 LTS+, Git, Python 3.11+, FFmpeg (on PATH), Kdenlive, Audacity.
param(
    [string]$Root = "D:\AIEC_MOVIE",
    [switch]$WithComfyUI,
    [switch]$WithIndicF5
)
$ErrorActionPreference = "Stop"
$Repo = (Resolve-Path "$PSScriptRoot\..\..").Path

$folders = @(
  "00_MASTER_DOCUMENTS","01_SCRIPT_MARATHI","02_CHARACTER_BIBLE","03_CHARACTER_MODELS","04_ENVIRONMENTS",
  "05_ELEVATOR_ASSETS","06_ANIMATION","07_CAMERA_SHOTS","08_AUDIO_MALE","09_AUDIO_FEMALE","10_MUSIC_SFX",
  "11_RENDER_TEMP","12_RENDER_FINAL","13_SUBTITLES","14_EDIT_PROJECT","15_EXPORT","16_LICENSES_AND_CREDITS")
foreach ($f in $folders) { New-Item -ItemType Directory -Force -Path (Join-Path $Root $f) | Out-Null }
Write-Host "Project folders ready in $Root"

# --- tool check -------------------------------------------------------------
foreach ($t in @("git","python","ffmpeg","blender")) {
  if (-not (Get-Command $t -ErrorAction SilentlyContinue)) { Write-Warning "$t not found on PATH" }
}
& blender --version 2>$null | Select-Object -First 1

# --- python deps for the pipeline -------------------------------------------
python -m pip install --upgrade pip
python -m pip install numpy scipy edge-tts fonttools brotli

# --- copy the generated script / manifest / subtitles into the project -------
Copy-Item "$Repo\aiec\production\generated\SCREENPLAY_MARATHI.md" "$Root\01_SCRIPT_MARATHI\" -Force
Copy-Item "$Repo\aiec\production\generated\manifest.*" "$Root\00_MASTER_DOCUMENTS\" -Force
Copy-Item "$Repo\aiec\production\generated\AIEC_MARATHI_SUBTITLES.srt" "$Root\13_SUBTITLES\" -Force

# --- optional: local AI tools (GPU recommended) ------------------------------
if ($WithComfyUI) {
  Push-Location $Root
  if (-not (Test-Path ComfyUI)) { git clone https://github.com/Comfy-Org/ComfyUI.git }
  Set-Location ComfyUI
  python -m venv venv; .\venv\Scripts\python -m pip install --upgrade pip
  Write-Host "Install the PyTorch build for your GPU first (see ComfyUI README), then:"
  Write-Host "  .\venv\Scripts\python -m pip install -r requirements.txt; .\venv\Scripts\python main.py"
  Pop-Location
}
if ($WithIndicF5) {
  python -m pip install git+https://github.com/AI4Bharat/IndicF5.git
  Write-Host "IndicF5: set AIEC_REF_<VOICE> and AIEC_REF_<VOICE>_TEXT for each licensed reference voice, then"
  Write-Host "  `$env:AIEC_TTS='indicf5'; python aiec\tools\build_manifest.py --tts"
}

# The blueprint also lists EL4CTEO/blender-skills (AI-agent skill files for Blender). Review that
# repository and its install script yourself before running it — it is not needed by this pipeline.
Write-Host "`nNext: python aiec\tools\build_manifest.py --tts   then   python aiec\blender\render_queue.py --project $Root --status"
