# VIctory-Pascal-Fix (GTX 1060 / 1070 / 1080 Ti)

Software **Mesh Shader emulation proxy** (`Compute + Vertex` via custom `d3d12.dll` / `meshemu`) and stability preset for **VIctory-NVIDIA**, allowing **NVIDIA Pascal (GTX 10-series)** GPUs without DX12 Ultimate hardware Mesh Shaders to render full 3D world geometry (buildings, roads, pier, interiors, and characters) instead of empty water.

---

## Tested Hardware & Performance

| Component | Specification |
| :--- | :--- |
| **CPU** | AMD Ryzen 5 2600 (6 Cores / 12 Threads) |
| **GPU** | NVIDIA GeForce GTX 1070 (8 GB GDDR5 — Pascal) |
| **RAM** | 16 GB DDR4 (+ 32 GB SSD Pagefile) |
| **OS** | Windows 10 / 11 (64-bit) with latest NVIDIA Drivers (SM 6.6) |
| **Profile / Res** | Xbox Series S (`1280x720`, DLSS OFF, Lighting/Reflections OFF) |
| **Performance** | **~4–6 FPS** (full world geometry rendered, stable outdoor walking) |

---

## What Was Changed / Optimized

* **Custom-built `d3d12.dll` (`meshemu` proxy):** Emulates `DispatchMesh` / `ExecuteIndirect` mesh pipelines using standard Compute + Vertex shaders supported on Pascal.
* **Removed Per-Frame Disk I/O Stalls:** Disabled synchronous `fflush(g_log)` disk logging on every draw call.
* **Failed PSO Caching (`0x80070057`):** Added caching for incompatible mesh/pixel shader pairs so the driver doesn't waste CPU cycles trying to recompile them every frame.
* **Crash-Free Launcher (`Play-GTX1070.cmd`):** Pre-configured with `VICTORY_RELAY=0`, `VICTORY_VRAM_BUDGET_MB=6500`, `VICTORY_EARLY_DEPTH=1`, and `VICTORY_MESH_TEST=keep:0123456789ab` to prevent `0x887A0006` (`DXGI_ERROR_DEVICE_HUNG`) crashes when stepping outside.

---

## How to Install & Run

### 1. Prerequisites
1. **Update NVIDIA Drivers** to the latest version supporting Shader Model 6.6.
2. **Set Windows Pagefile (Virtual Memory):** If you have 16 GB RAM, set a **24–32 GB Pagefile** on an SSD to prevent out-of-memory crashes during shader translation.
3. **Increase Windows GPU Timeout (`TdrDelay`):**
   * Press `Win + R`, type `regedit`, and press Enter.
   * Navigate to: `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers`
   * Right-click -> **New -> DWORD (32-bit) Value** -> Name it `TdrDelay` -> Set Value to **`20`** (Decimal).
   * **Reboot your PC** (required for Windows to apply the timeout).

### 2. Launch the Game
1. Extract **`VIctory-Pascal-GTX1070-Fix.zip`** anywhere (do **not** extract inside `System32` or `Program Files`).
2. Run **`Play-GTX1070.cmd`**.
3. Drag and drop your `game_scarlett_master.exe` into the console window and press **Enter**.
4. *(First launch only)* Wait a few minutes while the translator compiles the shader cache.

### 3. Recommended In-Game Settings (`F1` Menu)
Press **`F1`** in-game and make sure the following options are set:
* **CONSOLE:** `SERIES S (FASTER)`
* **DLSS:** `OFF` *(CRITICAL: Enabling DLSS/FrameGen on Pascal with this proxy causes a black screen!)*
* **RAY TRACING:** `OFF`
* **LIGHT ESTIMATE / REFLECTION ESTIMATE / WATER LIGHT:** `OFF` / `0`
* Click **PRELOAD SHADERS** and let it finish before entering the world.

---

## Known Issues & Limitations (Pascal / GTX 10-Series)
* **Missing geometry on specific meshes:** Certain objects (such as character heads/faces, hair, and some interior props like the snake terrarium) use specialized mesh pipelines that fail DX12 PSO validation (`0x80070057`) under software emulation and are skipped.
* **Black / unlit textures on some surfaces:** A few materials and props render black due to disabled ambient lighting (`LIGHT ESTIMATE: OFF`) and missing native FP16 / Mesh Shader hardware features on GTX 10-series GPUs.
* **Low framerate (~4–6 FPS):** Software `Compute + Vertex` emulation of 7,000–11,000 mesh draw calls per frame is heavily bottlenecked by Pascal's shader architecture.

---

## Optional FPS Tweaks
Open `Play-GTX1070.cmd` in Notepad to adjust `VICTORY_MESH_TEST`:
* `VICTORY_MESH_TEST=keep:0123456789ab` *(Default — renders ~75% of mesh pipelines for best balance of visuals & stability)*
* `VICTORY_MESH_TEST=keep:0123456789` *(Renders ~62% of mesh pipelines for +1–2 extra FPS)*
* Remove the `VICTORY_MESH_TEST` line completely for 100% geometry detail.

---

## Credits
* **[VIctory-NVIDIA](https://github.com)** — Base Xbox Series runtime & translator.
* **[FF7R-Mesh-Shaderless-patch](https://github.com)** — DirectX 12 Mesh Shader software emulation proxy (`meshemu`).
