from maya import cmds
from maya import mel
import os

def onMayaDroppedPythonFile(*args, **kwargs):
    pkg_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'CrazyBoxTools')
    result = cmds.confirmDialog(
        title='CrazyBox Tools',
        message='Where would you like to place the CrazyBox button?',
        button=['New Shelf', 'Current Shelf', 'Cancel'],
        defaultButton='New Shelf',
        cancelButton='Cancel',
        dismissString='Cancel'
    )

    if result == 'Cancel':
        print('[CrazyBox] Installation cancelled.')
        return
        
    button_cmd = (
        f'import sys; '
        f'tmp_path = r"{pkg_dir}"; '
        f'sys.path.append(tmp_path) if tmp_path not in sys.path else None; '
        f'import crazy_box_tools; '
        f'crazy_box_tools.cleanUp_ui()'
    )
    
    if result == 'New Shelf':
        shelf_name = 'CrazyBox'
        if not cmds.shelfLayout(shelf_name, exists=True):
            mel.eval(f'addNewShelfTab "{shelf_name}";')
        else:
            cmds.tabLayout('ShelfLayout', edit=True, selectTab=shelf_name)
    else:
        shelf_name = cmds.tabLayout('ShelfLayout', query=True, selectTab=True)
    
    btn_name = 'CrazyBox_launcher_btn'
    
    if cmds.shelfButton(btn_name, exists=True):
        cmds.deleteUI(btn_name)

    icon_path = os.path.join(pkg_dir, 'cbt_128.png')
    cmds.shelfButton(
        btn_name,
        parent=shelf_name,
        label='CrazyBox',
        image=icon_path,
        sourceType='python',
        command=button_cmd,
        annotation='CrazyBox Tools'
    )
    
    print(f'[CrazyBox] Installed successfully to shelf: {shelf_name}')