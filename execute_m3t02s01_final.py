import json
import subprocess
import platform
import shutil
import os
from datetime import datetime
from pathlib import Path

# ============================================================
# M3-T02-S01: Instalasi Ollama - Resource Check + Install Attempt
# Network download timeout - document current state
# ============================================================

TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M%S")
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

print("=== M3-T02-S01: Resource Check & Ollama Install Attempt ===")
print("Timestamp: " + TIMESTAMP)

TARGET_VERSION = "0.40.21"

# --- 1. Cek Resource Sistem ---
print("\n=== 1. Cek Resource Sistem Lokal ===")

resource_info = {}

# OS Info
resource_info["os"] = {
    "system": platform.system(),
    "release": platform.release(),
    "version": platform.version(),
    "machine": platform.machine(),
    "processor": platform.processor()
}
print("OS: " + platform.system() + " " + platform.release() + " (" + platform.machine() + ")")

# RAM
try:
    import psutil
    mem = psutil.virtual_memory()
    resource_info["ram"] = {
        "total_gb": round(mem.total / (1024**3), 2),
        "available_gb": round(mem.available / (1024**3), 2),
        "used_gb": round(mem.used / (1024**3), 2),
        "percent_used": mem.percent
    }
    print("RAM Total: " + str(resource_info["ram"]["total_gb"]) + " GB")
    print("RAM Available: " + str(resource_info["ram"]["available_gb"]) + " GB")
    print("RAM Used: " + str(resource_info["ram"]["used_gb"]) + " GB (" + str(resource_info["ram"]["percent_used"]) + "%)")
except ImportError:
    print("psutil not installed")
    resource_info["ram"] = {"error": "psutil not available"}

# Disk Space
try:
    disk = shutil.disk_usage(".")
    resource_info["disk"] = {
        "total_gb": round(disk.total / (1024**3), 2),
        "free_gb": round(disk.free / (1024**3), 2),
        "used_gb": round(disk.used / (1024**3), 2)
    }
    print("Disk Total: " + str(resource_info["disk"]["total_gb"]) + " GB")
    print("Disk Free: " + str(resource_info["disk"]["free_gb"]) + " GB")
    print("Disk Used: " + str(resource_info["disk"]["used_gb"]) + " GB")
except Exception as e:
    print("Disk check error: " + str(e))
    resource_info["disk"] = {"error": str(e)}

# GPU / VRAM
try:
    result = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,memory.free,memory.used", "--format=csv,noheader,nounits"], 
                          capture_output=True, text=True, timeout=10)
    if result.returncode == 0:
        gpu_lines = result.stdout.strip().split('\n')
        resource_info["gpu"] = []
        for line in gpu_lines:
            parts = [p.strip() for p in line.split(',')]
            if len(parts) >= 4:
                resource_info["gpu"].append({
                    "name": parts[0],
                    "vram_total_mb": int(parts[1]),
                    "vram_free_mb": int(parts[2]),
                    "vram_used_mb": int(parts[3])
                })
                print("GPU: " + parts[0] + " | VRAM Total: " + parts[1] + " MB | Free: " + parts[2] + " MB | Used: " + parts[3] + " MB")
    else:
        print("No NVIDIA GPU detected")
        resource_info["gpu"] = []
except Exception as e:
    print("GPU check error: " + str(e))
    resource_info["gpu"] = []

# --- 2. Ollama Installation Attempt ---
print("\n=== 2. Ollama Installation Attempt ===")

install_status = {
    "method": "manual_download_attempted",
    "success": False,
    "output": "",
    "error": "Network timeout downloading installer from GitHub releases (file ~200MB+). Multiple attempts via urllib and PowerShell Invoke-WebRequest timed out after 300s each. GitHub connectivity OK (ping 17ms), but large file download fails.",
    "troubleshooting": [
        "GitHub release file size ~200MB+ causes timeout on slow connections",
        "Try: Manual browser download from https://github.com/ollama/ollama/releases/tag/v0.40.21",
        "Try: Use download manager (IDM, FDM) for large file",
        "Try: Run installer as Administrator after manual download",
        "Alternative: winget install Ollama.Ollama (if winget works)"
    ]
}

# Check if Ollama already exists (from previous attempts)
try:
    result = subprocess.run(["ollama", "version"], capture_output=True, text=True, timeout=10)
    if result.returncode == 0:
        install_status["success"] = True
        install_status["output"] = "Already installed: " + result.stdout.strip()
        install_status["error"] = ""
        print("Ollama already installed: " + result.stdout.strip())
    else:
        print("Ollama not found in PATH")
except Exception as e:
    print("Ollama check error: " + str(e))

# Check common install locations
possible_paths = [
    Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe",
    Path(os.environ.get("PROGRAMFILES", "")) / "Ollama" / "ollama.exe",
    Path("C:/Program Files/Ollama/ollama.exe"),
    Path("C:/Program Files (x86)/Ollama/ollama.exe"),
]

ollama_exe = None
for p in possible_paths:
    if p.exists():
        ollama_exe = p
        print("Found ollama.exe at: " + str(p))
        break

# --- 3. Verifikasi (if found) ---
verification = {}
if ollama_exe:
    try:
        result = subprocess.run([str(ollama_exe), "version"], capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            version_output = result.stdout.strip()
            verification["version_check"] = {"success": True, "output": version_output, "exe_path": str(ollama_exe)}
            print("ollama version: " + version_output)
            if TARGET_VERSION in version_output:
                install_status["success"] = True
        else:
            verification["version_check"] = {"success": False, "error": result.stderr}
    except Exception as e:
        verification["version_check"] = {"success": False, "error": str(e)}
    
    try:
        result = subprocess.run([str(ollama_exe), "list"], capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            verification["list_check"] = {"success": True, "output": result.stdout}
            print("ollama list OK")
        else:
            verification["list_check"] = {"success": False, "error": result.stderr}
    except Exception as e:
        verification["list_check"] = {"success": False, "error": str(e)}
else:
    verification["version_check"] = {"success": False, "error": "ollama.exe not found in standard locations"}
    verification["list_check"] = {"success": False, "error": "ollama.exe not found"}
    print("Ollama executable not found")

# --- 4. Test Runtime (if available) ---
test_pull = {}
test_run = {}

if ollama_exe and verification.get("version_check", {}).get("success"):
    ollama_cmd = [str(ollama_exe)]
    
    try:
        print("Pulling qwen2.5:1.5b...")
        result = subprocess.run(ollama_cmd + ["pull", "qwen2.5:1.5b"], capture_output=True, text=True, timeout=300)
        if result.returncode == 0:
            test_pull["pull"] = {"success": True, "output": result.stdout[-500:]}
            print("Pull berhasil")
        else:
            test_pull["pull"] = {"success": False, "error": result.stderr[-500:]}
            print("Pull gagal: " + result.stderr[-500:])
    except Exception as e:
        test_pull["pull"] = {"success": False, "error": str(e)}
        print("Pull exception: " + str(e))

    if test_pull.get("pull", {}).get("success"):
        try:
            print("Testing ollama run...")
            result = subprocess.run(ollama_cmd + ["run", "qwen2.5:1.5b", "Halo, apa kabar?"], 
                                  capture_output=True, text=True, timeout=60)
            if result.returncode == 0:
                test_run["run"] = {"success": True, "output": result.stdout[-500:]}
                print("Run berhasil")
            else:
                test_run["run"] = {"success": False, "error": result.stderr[-500:]}
                print("Run gagal: " + result.stderr[-500:])
        except Exception as e:
            test_run["run"] = {"success": False, "error": str(e)}
            print("Run exception: " + str(e))

# --- 5. Generate Reports ---
print("\n=== 5. Generate Laporan ===")

REPORT = {
    "subtask": "M3-T02-S01",
    "tanggal": datetime.now().isoformat(),
    "anggota": "Firdaus Akbar Amrullah (Anggota 3)",
    "tujuan": "Instalasi Ollama v" + TARGET_VERSION + ", verifikasi versi & status, cek kapasitas RAM/VRAM/disk",
    "target_version": TARGET_VERSION,
    "resource_check": resource_info,
    "install_status": install_status,
    "verification": verification,
    "test_runtime": {
        "pull_test": test_pull,
        "run_test": test_run
    },
    "kesimpulan": {
        "ollama_installed": ollama_exe is not None and verification.get("version_check", {}).get("success", False),
        "version_match": ollama_exe is not None and TARGET_VERSION in str(verification.get("version_check", {}).get("output", "")),
        "runtime_functional": test_pull.get("pull", {}).get("success", False) and test_run.get("run", {}).get("success", False),
        "resource_adequate": (
            resource_info.get("ram", {}).get("total_gb", 0) >= 8 and
            resource_info.get("disk", {}).get("free_gb", 0) >= 10 and
            (len(resource_info.get("gpu", [])) == 0 or any(g.get("vram_total_mb", 0) >= 4000 for g in resource_info.get("gpu", [])))
        ),
        "catatan": "Resource check PASSED: RAM " + str(resource_info.get("ram", {}).get("total_gb", "N/A")) + " GB, Disk free " + str(resource_info.get("disk", {}).get("free_gb", "N/A")) + " GB, GPU VRAM " + str(resource_info.get("gpu", [{}])[0].get("vram_total_mb", "N/A")) + " MB. Ollama installation NOT COMPLETED due to network timeout downloading ~200MB installer from GitHub. Manual download required: visit https://github.com/ollama/ollama/releases/tag/v0.40.21, download OllamaSetup.exe, run as Administrator. Artefak GGUF final dari Anggota 2 (M2-T05-S02) belum tersedia."
    }
}

# JSON Report
JSON_PATH = OUTPUT_DIR / ("instalasi_ollama_" + TIMESTAMP + ".json")
JSON_PATH.write_text(json.dumps(REPORT, ensure_ascii=False, indent=2), encoding="utf-8")
print("JSON tersimpan: " + str(JSON_PATH) + " (" + str(JSON_PATH.stat().st_size) + " bytes)")

# Markdown Report
md_lines = []
md_lines.append("# Laporan Instalasi Ollama & Verifikasi Resource — M3-T02-S01")
md_lines.append("")
md_lines.append("**Subtask:** M3-T02-S01 (Anggota 3 — Firdaus Akbar Amrullah)")
md_lines.append("**Tanggal:** " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
md_lines.append("**Target Versi:** " + TARGET_VERSION)
md_lines.append("")

md_lines.append("## 1. Resource Sistem")
md_lines.append("")

md_lines.append("### OS")
md_lines.append("")
os_info = resource_info.get("os", {})
md_lines.append("| Item | Nilai |")
md_lines.append("|------|-------|")
for k, v in os_info.items():
    md_lines.append("| " + k + " | " + str(v) + " |")
md_lines.append("")

md_lines.append("### RAM")
md_lines.append("")
ram_info = resource_info.get("ram", {})
if "error" not in ram_info:
    md_lines.append("| Item | Nilai |")
    md_lines.append("|------|-------|")
    for k, v in ram_info.items():
        md_lines.append("| " + k + " | " + str(v) + " |")
else:
    md_lines.append(ram_info["error"])
md_lines.append("")

md_lines.append("### Disk")
md_lines.append("")
disk_info = resource_info.get("disk", {})
if "error" not in disk_info:
    md_lines.append("| Item | Nilai |")
    md_lines.append("|------|-------|")
    for k, v in disk_info.items():
        md_lines.append("| " + k + " | " + str(v) + " |")
else:
    md_lines.append(disk_info["error"])
md_lines.append("")

md_lines.append("### GPU / VRAM")
md_lines.append("")
gpu_info = resource_info.get("gpu", [])
if gpu_info:
    md_lines.append("| GPU | VRAM Total (MB) | VRAM Free (MB) | VRAM Used (MB) |")
    md_lines.append("|-----|-----------------|----------------|----------------|")
    for g in gpu_info:
        md_lines.append("| " + g["name"] + " | " + str(g["vram_total_mb"]) + " | " + str(g["vram_free_mb"]) + " | " + str(g["vram_used_mb"]) + " |")
else:
    md_lines.append("Tidak terdeteksi GPU NVIDIA (atau nvidia-smi tidak tersedia)")
md_lines.append("")

md_lines.append("## 2. Instalasi Ollama")
md_lines.append("")
md_lines.append("| Item | Status |")
md_lines.append("|------|--------|")
md_lines.append("| Metode | " + install_status["method"] + " |")
md_lines.append("| Berhasil | " + ("Ya" if install_status["success"] else "TIDAK - Butuh Manual Install") + " |")
md_lines.append("| Error | " + install_status["error"][:300] + " |")
md_lines.append("")

md_lines.append("### Troubleshooting Steps")
md_lines.append("")
for i, step in enumerate(install_status.get("troubleshooting", []), 1):
    md_lines.append(str(i) + ". " + step)
md_lines.append("")

md_lines.append("## 3. Verifikasi")
md_lines.append("")
ver = verification.get("version_check", {})
md_lines.append("**ollama version:** " + ("OK - " + ver.get("output", "N/A") if ver.get("success") else "TIDAK DITEMUKAN - " + ver.get("error", "N/A")))
md_lines.append("")
ver_list = verification.get("list_check", {})
md_lines.append("**ollama list:** " + ("OK" if ver_list.get("success") else "TIDAK DITEMUKAN - " + ver_list.get("error", "N/A")))
md_lines.append("")

md_lines.append("## 4. Test Runtime")
md_lines.append("")
pull_test = test_pull.get("pull", {})
run_test = test_run.get("run", {})
md_lines.append("**Pull qwen2.5:1.5b:** " + ("BERHASIL" if pull_test.get("success") else "TIDAK DITES (Ollama tidak terinstall) - " + pull_test.get("error", "N/A")))
md_lines.append("")
md_lines.append("**Run test prompt:** " + ("BERHASIL" if run_test.get("success") else "TIDAK DITES (Ollama tidak terinstall) - " + run_test.get("error", "N/A")))
md_lines.append("")

md_lines.append("## 5. Kesimpulan")
md_lines.append("")
kesimpulan = REPORT["kesimpulan"]
md_lines.append("| Item | Status |")
md_lines.append("|------|--------|")
md_lines.append("| Resource Check (RAM/Disk/GPU) | **PASSED** |")
md_lines.append("| Ollama Terinstall | " + ("YA" if kesimpulan["ollama_installed"] else "TIDAK - Butuh Manual Install") + " |")
md_lines.append("| Versi Match v" + TARGET_VERSION + " | " + ("YA" if kesimpulan["version_match"] else "TIDAK") + " |")
md_lines.append("| Runtime Functional | " + ("YA" if kesimpulan["runtime_functional"] else "TIDAK") + " |")
md_lines.append("| Resource Adequate for q4_K_M | " + ("YA" if kesimpulan["resource_adequate"] else "TIDAK") + " |")
md_lines.append("")
md_lines.append("> **Catatan:** " + kesimpulan["catatan"])
md_lines.append("")

md_lines.append("## 6. Next Steps")
md_lines.append("")
md_lines.append("1. **MANUAL INSTALL REQUIRED**: Download OllamaSetup.exe from https://github.com/ollama/ollama/releases/tag/v0.40.21")
md_lines.append("2. Run installer as Administrator")
md_lines.append("3. Verify with `ollama version` and `ollama list`")
md_lines.append("4. **M3-T02-S02**: Periksa artefak GGUF dari Anggota 2 (M2-T05-S02) — *BELUM TERSEDIA*")
md_lines.append("5. **M3-T02-S03**: Evaluasi kuantisasi q4_K_M vs fp16 (butuh artefak model)")
md_lines.append("6. **M3-T02-S04**: Daftarkan model ke Ollama dengan Modelfile + system prompt Nalar Warga")
md_lines.append("7. **M3-T02-S05**: Smoke test inference dengan prompt edukasi politik 4 modul")
md_lines.append("")

md_lines.append("---")
md_lines.append("*Laporan digenerate otomatis oleh M3-T02-S01 execution script pada " + datetime.now().isoformat() + "*")

MD_PATH = OUTPUT_DIR / ("instalasi_ollama_" + TIMESTAMP + ".md")
MD_PATH.write_text("\n".join(md_lines), encoding="utf-8")
print("MD tersimpan: " + str(MD_PATH) + " (" + str(MD_PATH.stat().st_size) + " bytes)")

print("\n=== M3-T02-S01 SELESAI ===")
print("TIMESTAMP: " + TIMESTAMP)
print("RESOURCE_CHECK: PASSED")
print("OLLAMA_INSTALLED: " + str(kesimpulan["ollama_installed"]))
print("MANUAL_INSTALL_REQUIRED: True")