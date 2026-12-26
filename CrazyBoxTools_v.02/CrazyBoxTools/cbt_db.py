# ==============================================================================
# CrazyBox Tools (v0.01) for Autodesk Maya
# Copyright (c) 2026 [Garpich]. All rights reserved.
#
# License: Free for personal, educational, and studio production use.
#          Selling or redistributing this tool (or derivatives) for profit
#          is strictly prohibited. See LICENSE file for full terms.
# Official Repository: https://github.com/Garpich/CrazyBox
# ==============================================================================
from maya import cmds
import maya.api.OpenMaya as om

obj_main_name = 'CrazyBox_tools_v01_ID_'
obj_sub_name = 'CrazyBox_sub_v01_ID_'

db_node = 'CrazyBoxToolsDataBase'

class CrazyBox_Undo:
    def __init__(self, tmp_name='action'):
        self.chunk_name = f'[CrazyBox]: {tmp_name}'
        self.undo_state = False

    def __enter__(self):
        self.undo_state = cmds.undoInfo(query=True, stateWithoutFlush=True)
        if self.undo_state:
            cmds.undoInfo(openChunk=True, chunkName=self.chunk_name)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.undo_state:
            cmds.undoInfo(closeChunk=True)
        return False

class CrazyBox_No_Undo:
    def __init__(self):
        self.undo_state = True

    def __enter__(self):
        self.undo_state = cmds.undoInfo(query=True, stateWithoutFlush=True)
        if self.undo_state:
            cmds.undoInfo(stateWithoutFlush=False)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.undo_state:
            cmds.undoInfo(stateWithoutFlush=True)
        return False

def _validate_uuid_(mobj):
    fn_node = om.MFnDependencyNode(mobj)
    current_uuid = fn_node.uuid().asString()
    saved_uuid = fn_node.findPlug('cbt_uuid', False).asString()
    valid = True if current_uuid == saved_uuid else False
    return valid, fn_node

def check_db(self):
    global db_node
    node_valid = False
    fn_node = None

    if self.db_h_mobj and self.db_h_mobj.isValid() and self.db_h_mobj.isAlive():
        try:
            node_valid, fn_node = _validate_uuid_(self.db_h_mobj.object())
        except Exception as error:
            print(f"[CrazyBox #db-001]: Error reading UUID from memory: {error}")

    if not node_valid and cmds.objExists(db_node):
        try:
            sel_list = om.MSelectionList()
            sel_list.add(db_node)
            mobj = sel_list.getDependNode(0)
            node_valid, fn_node = _validate_uuid_(mobj)
            if node_valid:
                self.db_h_mobj = om.MObjectHandle(mobj)
        except Exception as error:
            print(f"[CrazyBox #db-002]: Error validating node from scene: {error}")

    if node_valid and fn_node:
        try:
            self.db_mfn = fn_node
            db_node = fn_node.absoluteName()
            
            return True
        except Exception as error:
            print(f"[CrazyBox #db-003]: Attribute structure error: {error}. Recreating...")

    return False

def start_db(self):
    if not check_db(self):
        create_db(self)
        return True
    return False

def mobj_db_check(self):
    global db_node
    if self.db_h_mobj and self.db_h_mobj.isValid() and self.db_h_mobj.isAlive():
        try:
            if not self.db_mfn:
                self.db_mfn = om.MFnDependencyNode(self.db_h_mobj.object())
            db_node = self.db_mfn.absoluteName()
        except Exception as error:
            print(f'[CrazyBox #db-008]: {error}')
            return False
        return True
    return False

def create_db(self):
    cmds.warning(f'{self.txt_creat_db_node}')
    try:
        was_enabled = cmds.undoInfo(query=True, stateWithoutFlush=True)
        cmds.undoInfo(stateWithoutFlush=False)
    
        global db_node
        if cmds.objExists(db_node):
            cmds.delete(db_node)
            print(f'[CrazyBox]: removed old database node (network): {db_node}')

        dg_mod = om.MDGModifier()
        db_mobj = dg_mod.createNode('network')
        dg_mod.renameNode(db_mobj, db_node)
        dg_mod.doIt()
        
        self.db_h_mobj = om.MObjectHandle(db_mobj)
        self.db_mfn = om.MFnDependencyNode(db_mobj)
        db_node = self.db_mfn.absoluteName()

        cmds.addAttr(db_node, ln='version', dt='string')
        cmds.setAttr(f'{db_node}.version', self.main_version, type='string')

        cmds.addAttr(db_node, ln='target_jnt', dt='string')
        cmds.setAttr(f'{db_node}.target_jnt', '', type='string')
            
        cmds.addAttr(db_node, ln='target_index', at='short', dv = -1)

        for trs in ('translate', 'rotate', 'scale'):
            cmds.addAttr(db_node, ln=f'startPose_{trs}', at='double3')
            def_val = 1.0 if trs == 'scale' else 0.0
            for axis in ('X', 'Y', 'Z'):
                cmds.addAttr(db_node, ln=f'startPose_{trs}{axis}', at='double', dv=def_val, p=f'startPose_{trs}')
        
        for ixd in range(10):
            cmds.addAttr(db_node, ln=f'slot{ixd}', dt='string')
            for trs in ('translate', 'rotate', 'scale'):
                cmds.addAttr(db_node, ln=f'slot{ixd}_{trs}', at='double3')
                def_val = 1.0 if trs == 'scale' else 0.0
                for axis in ('X', 'Y', 'Z'):
                    cmds.addAttr(db_node, ln=f'slot{ixd}_{trs}{axis}', at='double', dv=def_val, p=f'slot{ixd}_{trs}')

        cmds.addAttr(db_node, ln='layer_name', dt='string')
        cmds.setAttr(f'{db_node}.layer_name', 'defaultLayer', type='string')

        cmds.addAttr(db_node, ln='root_jnt', dt='string')
        cmds.setAttr(f'{db_node}.root_jnt', '', type='string')

        for trs in ('translate', 'rotate'): 
            cmds.addAttr(db_node, ln=f'invert_{trs}', at='short3')
            for axis in ('X', 'Y', 'Z'):
                cmds.addAttr(db_node, ln=f'invert_{trs}{axis}', at='short', dv=0, p=f'invert_{trs}')

        #--------------------------------------------#
        true_uuid = self.db_mfn.uuid().asString()
        ihi_plug = self.db_mfn.findPlug("isHistoricallyInteresting", False)
        ihi_plug.setInt(0)

        cmds.addAttr(db_node, ln='cbt_uuid', dt='string')
        cmds.setAttr(f'{db_node}.cbt_uuid', true_uuid, type='string')
    except Exception as error:
        print(f'[CrazyBox #db-007]: {error}')
    finally:
        if was_enabled:
            cmds.undoInfo(stateWithoutFlush=True)

def get(self, name=None, index=None, value=None, trs ='', axis=''):
    bufferVal = None

    if value is None:
        if name == 'slot':
            bufferVal = cmds.getAttr(f'{db_node}.slot{index}')
        elif name == 'invert':
            if trs == 'all':
                bufferVal = {}
                for tmp_trs in ('translate', 'rotate'):
                    bufferVal[tmp_trs] = {}
                    for tmp_axis in ('X', 'Y', 'Z'):
                        bufferVal[tmp_trs][tmp_axis] = m_get(self, f'invert_{tmp_trs}{tmp_axis}', 'int')
            else: 
                bufferVal = m_get(self, f'invert_{trs}{axis}', 'int')
        elif name == 'startPose':
            bufferVal = {}
            for tmp_trs in ('translate', 'rotate', 'scale'):
                bufferVal[tmp_trs] = {}
                xyz = cmds.getAttr(f'{db_node}.startPose_{tmp_trs}')[0]
                bufferVal[tmp_trs]['X'] = xyz[0]
                bufferVal[tmp_trs]['Y'] = xyz[1]
                bufferVal[tmp_trs]['Z'] = xyz[2]
        else:
            bufferVal = cmds.getAttr(f'{db_node}.{name}')
        return bufferVal
    else:
        if name == 'slot':
            if trs == '':
                for tmp_trs in ('translate', 'rotate', 'scale'):
                    xyz = cmds.getAttr(f'{db_node}.slot{index}_{tmp_trs}')[0]
                    cmds.setAttr(f'{value}.{tmp_trs}', *xyz)
                return
            else:
                tmp_trs = trs
                xyz = cmds.getAttr(f'{db_node}.slot{index}_{tmp_trs}')[0]
                cmds.setAttr(f'{value}.{tmp_trs}', *xyz)

def set(self, name=None, index=None, value='', trs='', axis='', val_type='str'):
    def_val = {
        'translate': (0.0, 0.0, 0.0),
        'rotate': (0.0, 0.0, 0.0),
        'scale': (1.0, 1.0, 1.0)}
    
    if name in ('target', 'slot'):
        if name == 'target':
            tmp_value = f'{value}' if value else ''
            cmds.setAttr(f'{db_node}.target_jnt', tmp_value, type='string')
            if value == '': 
                index = -1
            cmds.setAttr(f'{db_node}.target_index', index)
            tmp_name = 'startPose'

        elif name == 'slot':
            tmp_name  = f'slot{index}'
            cmds.setAttr(f'{db_node}.{tmp_name}', value, type='string')
        
        for tmp_trs in ('translate', 'rotate', 'scale'):
            attr_path = f'{tmp_name}_{tmp_trs}'
            if value == '':
                xyz = def_val[tmp_trs]
            else:
                xyz = cmds.getAttr(f'{value}.{tmp_trs}')[0]
            cmds.setAttr(f'{db_node}.{attr_path}', *xyz)

    elif name in ('layer_name', 'root_jnt'):
        tmp_value = f'{value}' if value else ''
        cmds.setAttr(f'{db_node}.{name}', tmp_value, type='string')


    elif name == 'invert':
        if trs == 'all':
            if not mobj_db_check(self): start_db(self)
            for tmp_trs in ('translate', 'rotate'):
                for tmp_axis in ('X', 'Y', 'Z'):
                    val = cmds.getAttr(f'{value}.{tmp_trs}{tmp_axis}')
                    m_set(self, f'invert_{tmp_trs}{tmp_axis}', val, 'int', False)
        else:
            m_set(self, f'invert_{trs}{axis}', value, 'int')
    else:
        if val_type == 'str':
            tmp_value = f'{value}' if value else ''
            cmds.setAttr(f'{db_node}.{name}', tmp_value, type='string')
        else:
            cmds.setAttr(f'{db_node}.{name}', value)

def _get_db_plug(self, attr, check=True):
    if check:
        if not mobj_db_check(self): return None
    return self.db_mfn.findPlug(attr, False)

def m_set(self, attr=None, value=None, db_type=None, check=True):
    try:
        plug = _get_db_plug(self, attr, check)
        if not plug: return

        if db_type == 'string': plug.setString(value)
        elif db_type == 'bool': plug.setBool(value)
        elif db_type in ('float', 'double'): plug.setDouble(value)
        elif db_type == 'int': plug.setInt(value)
    except Exception as error:
        print(f'[CrazyBox #db-004]: error writing {attr}: {error}')

def m_get(self, attr=None, db_type=None, check=True):
    try:
        plug = _get_db_plug(self, attr, check)
        if not plug: return None

        if db_type == 'string': return plug.asString()
        elif db_type == 'bool': return plug.asBool()
        elif db_type in ('float', 'double'): return plug.asDouble()
        elif db_type == 'int': return plug.asInt()

    except Exception as error:
        print(f'[CrazyBox #db-005]: error reading {attr}: {error}')
    return None


def act(self, name='', value=None, val_type=''):
    node_attr = f'{db_node}.{name}'
    try:
        if value is None:
            return cmds.getAttr(node_attr)
        else:
            if val_type == 'string':
                clean_str = f'{value}' if value else ''
                cmds.setAttr(node_attr, clean_str, type='string')
            elif val_type in ('double3', 'short3'):
                cmds.setAttr(node_attr, *value)
            else:
                cmds.setAttr(node_attr, value)
    except Exception as error:
        print(f"[CrazyBox #db-006]: {error}")
    return None

def settings(self, mode="load"):
    my_category = "CrazyBox_Tools"

    if mode == 'save':
        if not cmds.optionVar(exists='_crazyBox_init_'):
            cmds.optionVar(intValue=('_crazyBox_init_', 1), category=my_category)

        for wid_key, data in self.checkbox_mode_map.items():
            var_type = data[1]
            current_val = getattr(self, wid_key, data[0])

            if wid_key == 'cam_speed':
                cmds.optionVar(floatValue=('totalAnimateRollTime', current_val))
            elif var_type == 'bool':
                cmds.optionVar(iv=(wid_key, int(current_val)), category=my_category)
            elif var_type == 'int':
                cmds.optionVar(iv=(wid_key, current_val), category=my_category)
            elif var_type == 'float':
                cmds.optionVar(fv=(wid_key, current_val), category=my_category)
            elif var_type == 'string':
                str_val = current_val if current_val is not None else ''
                cmds.optionVar(sv=(wid_key, str_val), category=my_category)
            elif var_type == 'short3':
                cmds.optionVar(iv3=(wid_key, *current_val), category=my_category)
            elif var_type == 'short2':
                cmds.optionVar(iv2=(wid_key, *current_val), category=my_category)
            elif var_type == 'double3':
                cmds.optionVar(fv3=(wid_key, *current_val), category=my_category)
            
    elif mode == "load":
        if cmds.optionVar(exists='_crazyBox_init_'):
            for wid_key, data in self.checkbox_mode_map.items():
                var_type = data[1]
                if wid_key == 'cam_speed':
                    val = cmds.optionVar(query='totalAnimateRollTime')
                    self.cam_speed = val
                elif wid_key in ('popUp_chk', 'focus_chk', 'translate_chk', 'rotate_chk'):
                    setattr(self, wid_key, False)
                elif cmds.optionVar(exists=wid_key):
                    raw_val = cmds.optionVar(query=wid_key)
                    if var_type == "bool":
                        setattr(self, wid_key, bool(raw_val))
                    else:
                        setattr(self, wid_key, raw_val)
                else:
                    setattr(self, wid_key, data[0])
        else:
            settings(self, 'def')

    elif mode == "def":
        for wid_key, data in self.checkbox_mode_map.items():
            current_val = data[0]
            if wid_key == 'cam_speed':
                cmds.optionVar(floatValue=('totalAnimateRollTime', data[0]))
            setattr(self, wid_key, current_val)


