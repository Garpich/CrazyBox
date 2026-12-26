# CrazyBox Tools (v0.02) for Autodesk Maya 2027

**CrazyBox Tools** is a custom rigging and skinning toolset for Autodesk Maya 2027, built to let you rotate, translate, and test joint deformations in real time while painting skin weights—without selecting joints in the viewport or dropping your active brush tool.

> 📖 **Full Illustrated PDF User Guide** (`CrazyBox_tools_user_guide.pdf`) is included directly inside this folder and the release archive!

---

## ✨ Key Features

* **No-Select Joint Control:** Store up to 10 joints in quick-access slots and manipulate transforms smoothly via virtual scrubbers—without losing your active *Paint Skin Weights* context.
* **Context-Aware Radial Marking Menu:** Summon a radial menu under your cursor (`q` by default) to switch slots or pick active skin influences on the fly via Right-Click in Paint mode.
* **CrazyBox: Mini Me (Floating HUD):** A compact, semi-transparent viewport overlay featuring smart hover-focus automation—simply hover your cursor over the widget to activate hotkeys and scrubbers without clicking.
* **CrazyBox: Notepad (Calculator & Pose Parser):** A lightweight floating scratchpad with an inline math evaluator and a line-by-line joint transform command parser.
* **Non-Destructive Hotkeys & Smart Camera:** Intercepts shortcuts safely without modifying your native Maya Hotkey Sets, including surface-raycast *Fit View* in Paint/Sculpt/QuadDraw modes and cursor-based virtual scrubbers.

---

## 🚀 Installation

1. Download the latest release archive (or clone the repository) and place the `CrazyBoxTools_v.02` folder in a permanent directory on your drive *(the shelf button links directly to its path)*.
2. Drag and drop `dragDrop_Installer.py` directly into an active **Autodesk Maya 2027** viewport.
3. Choose **New Shelf** (creates a dedicated `CrazyBox` shelf tab) or **Current Shelf** to add the launch button.
4. Click the **CrazyBox** icon on your shelf to open the main interface.

---

## ⚙️ Compatibility & Notes

* **Primary Target:** Built and tested specifically for **Autodesk Maya 2027** (Python 3, Maya API 2.0, PySide6). *Support for older Maya versions is planned for future updates.*
* **Skinning Workflow:** Works out of the box with Maya's native *Paint Skin Weights* tool and Maya 2027's built-in skinning layers. The standalone third-party **ngSkinTools** plugin has not been tested yet.
* **Maya 2025 / 2026 Workaround:** If running on Maya 2025 or 2026, uncheck **Save active influence to slot** under `Settings (*) → paint mode` if you encounter API conflicts while saving influences.

---

## 📄 License
**CrazyBox Tools** is free to use for both personal and commercial 3D production projects. However, selling, sublicensing, or redistributing the tool itself (or modified versions of it) for profit is prohibited without explicit permission from the author.


*← Back to [CrazyBox Repository Overview](../)*
