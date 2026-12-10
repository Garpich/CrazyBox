# CrazyBox Tools for Autodesk Maya 2027

"It started out as just two buttons and three sliders, but things clearly got out of hand ;)"

CrazyBox is a custom rigging and skinning toolset for Autodesk Maya 2027, built to let you rotate, translate, and test joint deformations in real time while painting skin weights—without selecting joints in the viewport or dropping your active brush tool.

📖 Full Illustrated PDF User Guide (CrazyBox_Maya2027_User_Guide.pdf) is included directly inside the repository and release archive!

Key Features

1. No-Select Joint Control: Store up to 10 joints in quick-access slots and manipulate transforms smoothly via virtual scrubbers—without losing your active Paint Skin Weights context.  
2. Dual-State Pose Reset: Separate restore points for Session Start (revert only your latest tweaks per axis) and Saved Slot Pose (revert all the way back to the pose recorded when saved).  
3. Context-Aware Radial Marking Menu: Summon a radial menu under your cursor (q by default) to switch slots or pick active skin influences on the fly via Right-Click in Paint mode.  
4. CrazyBox: Mini Me (Floating HUD): A compact, semi-transparent viewport overlay featuring smart hover-focus automation—simply hover your cursor over the widget to activate hotkeys and scrubbers without clicking.  
5. CrazyBox: Notepad (Calculator & Pose Parser): A lightweight floating scratchpad with an inline math evaluator and a line-by-line joint transform command parser.  
6. Non-Destructive Hotkeys & Smart Camera: Intercepts shortcuts safely without modifying your native Maya Hotkey Sets, including surface-raycast Fit View in Paint/Sculpt modes and cursor-based virtual scrubbers.  
  
Installation  
  
1. Download the latest release archive (or clone this repository) and place the CrazyBox folder in a permanent directory on your drive.  
2. Drag and drop dragDrop_Installer.py directly into an active Autodesk Maya 2027 viewport.  
3. Choose New Shelf (creates a dedicated CrazyBox shelf tab) or Current Shelf to add the launch button.  
4. Click the CrazyBox icon on your shelf to launch the tool.  
  
Compatibility & Notes  
  
1. Supported Version: Autodesk Maya 2027 (Python 3, Maya API 2.0, PySide6). Support for older Maya versions is planned for future updates.  
2. Skinning Tools: Built for Maya's native Paint Skin Weights workflow and Maya 2027's built-in skinning layers. The standalone ngSkinTools plugin has not been tested yet.  
  
Support & Upcoming Tools  
  
CrazyBox is completely free and open to use! If it saves you time during rigging and skinning, feel free to support development or follow along for at least two more crazy tool ideas currently in the works:  

• Boosty (Free Posts, Devlogs & Support): [LINK]  
• SubscribeStar (Free Posts, Devlogs & Support): [LINK]  

CrazyBox: A tool for the fallen goddess. Pure dark side, pure hardcore.  
