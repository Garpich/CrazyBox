# ==============================================================================
# CrazyBox Tools (v0.01) for Autodesk Maya
# Copyright (c) 2026 [Garpich]. All rights reserved.
#
# License: Free for personal, educational, and studio production use.
#          Selling or redistributing this tool (or derivatives) for profit
#          is strictly prohibited. See LICENSE file for full terms.
# Official Repository: https://github.com/Garpich/CrazyBox
# ==============================================================================
import time
import math
import maya.api.OpenMaya as om
from maya import cmds
from maya import mel
from PySide6 import QtCore, QtGui
from PySide6.QtWidgets import QApplication

import cbt_db as db

def reset_sp_axis(self, trs, axis, value=None, can_copy=True):
    if value is not None:
        self.wid_lineEdit_cbt[trs][axis].setText(f'{value:.2f}')
        if self.sub_cbt_win:
            self.wid_scrubber_sub_cbt[trs][axis].setText(f'<<  {value:.3f}  >>')

        if can_copy and self.var_target_jnt:
            short_name = self.var_target_jnt.split('|')[-1]
            tmp_txt = f'# {short_name}.{trs}{axis}: {value:.3f}'
            print(tmp_txt)
            if self.copy_attr:
                copy_to_clipboard(tmp_txt)
    else:
        trsMap = ('translate', 'rotate', 'scale') if trs == 'all' else [trs]
        axisMap = ('X', 'Y', 'Z') if axis=='all' else [axis]
        for tmp_trs in trsMap:
            tmp_val = 1.0 if tmp_trs == 'scale' else 0.0
            for tmp_axis in axisMap:
                if self.var_target_jnt:
                    tmp_val = self.var_startPose[tmp_trs][tmp_axis]
                self.wid_lineEdit_cbt[tmp_trs][tmp_axis].setText(f'{tmp_val:.2f}')
                if self.sub_cbt_win:
                    self.wid_scrubber_sub_cbt[tmp_trs][tmp_axis].setText(f'<<  {tmp_val:.3f}  >>')

def update_slot(self, mode=None, jnt=None, index=None, oldIdx=None):
    if mode != 'clear' and not cmds.objExists(jnt):
        update_slot(self, 'clear', index=index)

    if mode == 'clear':
        flag = False
        self.var_slots_jnt[index] = ''
        db.set(self, 'slot', index)
        jnt = 'clear'

    elif mode == 'no_save':
        flag = True
        self.var_slots_jnt[index] = jnt
        db.set(self, f'slot{index}', value=jnt, val_type='str')
        for tmp_trs in ('translate', 'rotate', 'scale'):
            xyz = cmds.getAttr(f'{db.db_node}.slot{oldIdx}_{tmp_trs}')[0]
            cmds.setAttr(f'{db.db_node}.slot{index}_{tmp_trs}', *xyz)
    else:
        flag = True
        self.var_slots_jnt[index] = jnt
        db.set(self, 'slot', index, self.var_slots_jnt[index])

    update_ui_btn(self, 'slot', enable=flag, index=index)
    setText(self, 'slot', jnt, index)

def update_target(self, mode='', jnt=None, index=None):
    if mode != 'clear' and not cmds.objExists(jnt):
        update_target(self, 'clear')
        update_slot(self, 'clear', index=index)

    if mode == 'clear':
        tmp_jnt = self.var_target_jnt
        old_jnt = None
        tmp_index = self.var_target_index
        old_index = None
        flag = False
        self.var_target_jnt = ''
        self.var_target_index = -1
        self.var_startPose = {}
        db.set(self, 'target')

    elif mode == 'set':
        tmp_jnt = jnt
        old_jnt = self.var_target_jnt
        old_index = self.var_target_index
        flag = True
        self.var_target_jnt = jnt
        tmp_index = self.var_target_index = index
        db.set(self, 'target', index, jnt)
        start_pose_update(self)

    reset_sp_axis(self, 'all','all')
    setText(self, 'header', self.var_target_jnt)
    update_ui_btn(self, 'act', flag, tmp_index, old_index)
    if self.local_axis: local_axis(flag, tmp_jnt, old_jnt)
    if self.display_layer: display_layer(self, flag, tmp_jnt, old_jnt)

def f_float(val):
    text = val.strip()
    if not text or text == '-':
        return 0.0
    text = text.replace(',', '.')
    return float(text)

def setText(self, name=None, jnt=None, index=None):
    text = jnt.split('|')[-1] if jnt is not None else ''
    text_sub = text
    
    if name == 'header':
        if jnt == '': 
            text = 'CrazyBox Tools'
            text_sub = 'CrazyBox: mini me'
        txt_target = self.wid_header_btn
        if self.sub_cbt_win:
            self.sub_header_label.setText(text_sub)
    elif name == 'slot':
        if jnt == 'clear': text = ''
        txt_target = self.wid_tab_slotBtn[index]
    elif name == 'hi':
        if jnt == '': text = 'Hierarchy'
        txt_target = self.wid_hierarchy_btn

    old_text=txt_target.text()
    if old_text != text:
        metrics = QtGui.QFontMetrics(txt_target.font())
        available_width = txt_target.width() - round(15 * self.sf + 0.01)
        elided_text = metrics.elidedText(text, QtCore.Qt.TextElideMode.ElideRight, available_width)
        txt_target.setText(elided_text)

def update_ui_btn(self, mode=None, enable=None, index=None, old_index=None):
    if mode == 'act':      
        if enable:
            is_enabled = True
            indexMap = [index] if old_index in [-1, index, None] else [index, old_index]
        else:
            is_enabled = False
            indexMap = [index]

        for indx in indexMap:
            current_state = (indx == index) if is_enabled else False
            btn = self.wid_tab_slotBtn[indx]

            is_full = 'full' if self.var_slots_jnt[indx] else 'clear'

            btn_state = 'active' if current_state else is_full
            if index != -1 and btn_state != btn.property('state'):
                btn.setProperty('state', btn_state)
                btn.style().unpolish(btn)
                btn.style().polish(btn)
                btn.update()

    elif mode == 'slot':
        
        if self.wid_tab_resetBtn[index].isEnabled() != enable:
            self.wid_tab_resetBtn[index].setEnabled(enable)
            self.wid_tab_clearBtn[index].setEnabled(enable)
            btn = self.wid_tab_slotBtn[index]
            btn_state = 'full' if enable else 'clear'
            btn.setProperty('state', btn_state)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
            btn.update()

    elif mode == 'hi':
        btn = self.wid_hierarchy_btn
        if enable != btn.property('state'):
            btn.setProperty('state', enable)
            btn.style().unpolish(btn)
            btn.style().polish(btn)

def display_layer(self, mode=None, jnt=None, old_jnt=None):
    if not jnt:
        return
    if not cmds.objExists(self.var_layer_name):
        cmds.createDisplayLayer(name=self.var_layer_name, empty=True, number=1)
        cmds.setAttr(f'{self.var_layer_name}.overrideColorRGB', 0.89, 0.89, 0.89)
        cmds.setAttr(f'{self.var_layer_name}.overrideRGBColors', 1)

    old_layer = db.get(self, 'layer_name')

    if mode:
        if old_jnt != jnt:
            if old_jnt:
                if cmds.objExists(old_jnt) and old_layer != 'defaultLayer' and cmds.objExists(old_layer) and old_layer != self.var_layer_name:
                    cmds.editDisplayLayerMembers(old_layer, old_jnt, noRecurse=True)
                else:
                    cmds.editDisplayLayerMembers(self.var_layer_name, clear=True)

            tmp_layers = cmds.listConnections(f'{jnt}.drawOverride', type='displayLayer')
            tmp_layer = tmp_layers[0] if tmp_layers else 'defaultLayer'

            layer_to_save = 'defaultLayer' if tmp_layer == self.var_layer_name else tmp_layer

            cmds.editDisplayLayerMembers(self.var_layer_name, jnt, noRecurse=True)
            db.set(self, 'layer_name', value=layer_to_save, val_type='string')
    else:

        if old_layer != 'defaultLayer' and cmds.objExists(old_layer) and old_layer != self.var_layer_name:
            cmds.editDisplayLayerMembers(old_layer, jnt, noRecurse=True)
        else:
            cmds.editDisplayLayerMembers(self.var_layer_name, clear=True)
        db.set(self, 'layer_name', 'defaultLayer')

def local_axis(mode=None, jnt=None, old_jnt=None):
    if not jnt:
        return
    if mode:
        if jnt != old_jnt:
            cmds.setAttr(f'{jnt}.displayLocalAxis', 1)
            if old_jnt and cmds.objExists(old_jnt):
                cmds.setAttr(f'{old_jnt}.displayLocalAxis', 0)
    else:
        try:
            cmds.setAttr(f'{jnt}.displayLocalAxis', 0)
        except Exception as error:
            print(f'[CrazyBox #core-005]: {error}')

def copy_name(jnt_target):
    short_jnt_name = jnt_target.split('|')[-1]
    copy_to_clipboard(short_jnt_name)

def copy_to_clipboard(txt):
    try:
        app = QApplication.instance()
        if app:
            app.clipboard().setText(txt)
    except Exception as error:
        print(f'[CrazyBox #core-001]: {error}')

def copy_attr_to_clipboard(self, jnt_target):
    if not jnt_target:
        return
    txt = ''
    short_jnt_name = jnt_target.split('|')[-1]
    txt = f'---> {short_jnt_name} <---'
    for trs in ('translate', 'rotate', 'scale'):
        if trs == 'scale' and not self.copy_scale:
            continue
        value = cmds.getAttr(f'{jnt_target}.{trs}')[0]
        txt += '\n'
        txt += f'# {short_jnt_name}.{trs}: {value[0]:.3f}, {value[1]:.3f}, {value[2]:.3f}'
    copy_to_clipboard(txt)

def start_pose_update(self):
    for trs in ('translate', 'rotate', 'scale'):
        x,y,z = cmds.getAttr(f'{self.var_target_jnt}.{trs}')[0]
        self.var_startPose[trs] = {'X': x, 'Y': y, 'Z': z}

def cntx_check(self):
    if 'artAttrSkinContext' in self.current_maya_context: 
        return 'art'
    elif 'ngst2PaintContext' in self.current_maya_context:
        return 'ngst2' 
    elif 'sculptMeshCacheContext' in self.current_maya_context or 'sculptContext' in self.current_maya_context:
        return 'sculpt'
    elif 'nexQuadDrawCtx' in self.current_maya_context:
        return 'quaddraw'
    return False

def art_save_experimental(self, cntx):
    if not cntx: return
    
    if cntx == 'art':
        paintJoint = cmds.artAttrSkinPaintCtx(self.current_maya_context, query=True, influence=True)
        if paintJoint:
            long_names = cmds.ls(paintJoint, long=True)
            full_jnt_name = long_names[0]
            return full_jnt_name
        
    elif cntx == 'ngst2':
        
        #from ngSkinTools2 import api as ng_api
        #from ngSkinTools2.api import target_info

        selected = cmds.ls(sl=True)
        if selected:
            mesh = selected[0]
            try:
                from ngSkinTools2 import api as ng_api
                layers_cfg = ng_api.init_layers(mesh)
                layer = layers_cfg.current_layer()
                if layer is not None:
                    target = layer.paint_target
                    
                    if isinstance(target, str):
                        print(f"[CrazyBox]: ngSkin2 active paint target — special mask: {target}")
                        return None
                        
                    if isinstance(target, int):
                        all_influences = ng_api.target_info.list_influences(mesh)
                        for inf in all_influences:
                            if inf.logicalIndex == target:
                                return inf.path  
            except Exception as error:
                print(f'[CrazyBox #core-006]: {error}')
    return None

def art_select(target, cntx):
    if not cntx: return
    short_target = target.split('|')[-1]
    if cntx == 'art':
        mel.eval(f'selectSmoothSkinInfluence "{short_target}" 1;')

    elif cntx == 'ngst2':
        try:
            from ngSkinTools2 import api as ng_api
            #from ngSkinTools2.api import target_info
            
            selected = cmds.ls(sl=True)
            if not selected:
                return
            
            mesh = selected[0]
            layers_cfg = ng_api.LayersConfiguration(mesh)
            layer = layers_cfg.current_layer()
            
            if layer:
                all_influences = ng_api.target_info.list_influences(mesh)
                target_index = None
                
                for inf in all_influences:
                    if inf.path == target:
                        target_index = inf.logicalIndex
                        break
                else:
                    for inf in all_influences:
                        if inf.path.split('|')[-1] == short_target:
                            target_index = inf.logicalIndex
                            break

                if target_index is not None:
                    layer.paint_target = target_index
                    print(f"[CrazyBox]: ngSkin2 switched to: {short_target} (Index: {target_index})")
                else:
                    print(f"[CrazyBox]: Bone {short_target} not found in the current skin cluster.")
                    
        except Exception:
            mel.eval(f'selectSmoothSkinInfluence "{short_target}" 0;')

def hotkey_init(self):
    for tmp_key in ('popUp', 'focus', 'translate', 'rotate'):
        hotkey_settings(self, tmp_key)

def hotkey_settings(self, key_name):
    key_val = getattr(self, f'{key_name}_key')

    clean_char = str(key_val).strip().upper()
    qt_key_seq  = QtGui.QKeySequence.fromString(clean_char)
    if not qt_key_seq.isEmpty():
        qt_key_id = qt_key_seq[0].key()
    else:
        qt_key_id = QtCore.Qt.Key.Key_unknown

    setattr(self, f'key_{key_name}_key', qt_key_id)

def camera_jnt_focus_default(self, target_jnt=None, force_focus=False, impact=None):               
    if (not self.cam_focus and not force_focus) or not target_jnt:
        return

    target_name = 'CrazyBoxCamTempTarget'
    try:
        if not (self.mobj_h_target_cam and self.mobj_h_target_cam.isValid() and self.mobj_h_target_cam.isAlive()):
            camera_target(self, target_name)

        fn_dag = om.MFnDagNode(self.mobj_target_cam)
        shape_mobj = fn_dag.child(0)
        fn_shape = om.MFnDependencyNode(shape_mobj)
        fn_shape.findPlug('radius', False).setDouble(self.cam_offset)

        focus_target = fn_dag.fullPathName()

        if impact:
            tmp_loc = impact
        else:
            sel_target = om.MGlobal.getSelectionListByName(target_jnt)
            dag_path = sel_target.getDagPath(0)
            fn_xform = om.MFnTransform(dag_path)
            xform_loc = fn_xform.translation(om.MSpace.kWorld)
            tmp_loc = xform_loc

            if self.cam_hi:
                x_min, y_min, z_min, x_max, y_max, z_max = cmds.xform(target_jnt, query=True, boundingBox=True, worldSpace=True)
                new_X_min = min(xform_loc[0], x_min)
                new_Y_min = min(xform_loc[1], y_min)
                new_Z_min = min(xform_loc[2], z_min)

                new_X_max = max(xform_loc[0], x_max)
                new_Y_max = max(xform_loc[1], y_max)
                new_Z_max = max(xform_loc[2], z_max)

                max_dist_x = new_X_max - new_X_min
                max_dist_y = new_Y_max - new_Y_min
                max_dist_z = new_Z_max - new_Z_min

                new_center_X = (new_X_max + new_X_min) / 2.0
                new_center_Y = (new_Y_max + new_Y_min) / 2.0
                new_center_Z = (new_Z_max + new_Z_min) / 2.0

                final_chain_size = max(max_dist_x, max_dist_y, max_dist_z)
                if final_chain_size >= self.cam_offset * 2:
                    focus_target = target_jnt
                    tmp_loc = (0.0, 0.0, 0.0)
                else:
                    tmp_loc = (new_center_X, new_center_Y, new_center_Z)

        fn_dag.findPlug('translateX', False).setDouble(tmp_loc[0])
        fn_dag.findPlug('translateY', False).setDouble(tmp_loc[1])
        fn_dag.findPlug('translateZ', False).setDouble(tmp_loc[2])

        cmds.viewFit(focus_target, animate=self.cam_anim, fitFactor=self.cam_fitf, center=self.cam_slide)
        camera_target(self, live_flag=False)

    except Exception as error:
        print(f'[CrazyBox #core-002]: {error}')

def camera_target(self, target_name='CrazyBoxCamTempTarget', live_flag=True):
    target_ok = bool(
        self.mobj_h_target_cam 
        and self.mobj_h_target_cam.isValid() 
        and self.mobj_h_target_cam.isAlive()
    )

    if target_ok and not live_flag:
        dag_mod = om.MDagModifier()
        dag_mod.deleteNode(self.mobj_target_cam)
        dag_mod.doIt()
        self.mobj_target_cam = None
        self.mobj_h_target_cam = None

    if live_flag and not target_ok:
        dag_mod = om.MDagModifier()
        transform_mobj = dag_mod.createNode('transform')
        dag_mod.renameNode(transform_mobj, target_name)
        
        shape_mobj = dag_mod.createNode('implicitSphere', transform_mobj)
        dag_mod.renameNode(shape_mobj, f'{target_name}_Shape')
        dag_mod.doIt()

        self.mobj_target_cam = transform_mobj
        self.mobj_h_target_cam = om.MObjectHandle(transform_mobj)

        fn_dep = om.MFnDependencyNode(transform_mobj)
        fn_dep.findPlug('lodVisibility', False).setBool(False)
        fn_dep.findPlug('overrideEnabled', False).setBool(True)
        fn_dep.findPlug('overrideVisibility', False).setBool(False)

def impact(self):
    import maya.api.OpenMayaUI as omui
    active_view = omui.M3dView.active3dView()
    screen_x = int(self._local_pos_[0])
    screen_y = int(self._local_pos_[1])

    ray_source = om.MPoint()
    ray_direction = om.MVector()
    active_view.viewToWorld(screen_x, screen_y, ray_source, ray_direction)

    float_source = om.MFloatPoint(ray_source)
    float_dir = om.MFloatVector(ray_direction)

    target_paths = []
    seen_paths = set()

    # 1. Собираем все меши из текущего выделения (Paint Skin Weights / активная сетка ретопологии)
    selection = om.MGlobal.getActiveSelectionList()
    for i in range(selection.length()):
        try:
            dag = selection.getDagPath(i)
            collect_mesh_shapes(dag, target_paths, seen_paths)
        except Exception:
            continue

    # 2. Добавляем все меши в режиме Make Live (актуально для Quad Draw)
    live_objs = cmds.ls(live=True, long=True) or []
    if live_objs:
        live_sel = om.MSelectionList()
        for obj in live_objs:
            try:
                live_sel.add(obj)
            except Exception:
                continue
        for i in range(live_sel.length()):
            try:
                dag = live_sel.getDagPath(i)
                collect_mesh_shapes(dag, target_paths, seen_paths)
            except Exception:
                continue

    hilite_objs = cmds.ls(hilite=True, long=True) or []
    if hilite_objs:
        hilite_sel = om.MSelectionList()
        for obj in hilite_objs:
            try:
                hilite_sel.add(obj)
            except Exception:
                continue
        for i in range(hilite_sel.length()):
            try:
                dag = hilite_sel.getDagPath(i)
                collect_mesh_shapes(dag, target_paths, seen_paths)
            except Exception:
                continue
    if not target_paths:
        return None

    best_hit_point = None
    min_ray_param = 999999.0

    for dag in target_paths:
        try:
            fn_mesh = om.MFnMesh(dag)
            intersection = fn_mesh.closestIntersection(
                float_source,
                float_dir,
                om.MSpace.kWorld,
                999999.0,
                False
            )
            if intersection:
                hit_point, hit_ray_param, *_ = intersection
                if hit_ray_param < min_ray_param:
                    min_ray_param = hit_ray_param
                    best_hit_point = hit_point
        except Exception:
            continue

    if best_hit_point is not None:
        return (best_hit_point.x, best_hit_point.y, best_hit_point.z)
    return None

def collect_mesh_shapes(dag_path, out_list, seen_set):
    if dag_path.hasFn(om.MFn.kMesh):
        fn_dag = om.MFnDagNode(dag_path)
        if not fn_dag.isIntermediateObject:
            full_name = dag_path.fullPathName()
            if full_name not in seen_set:
                seen_set.add(full_name)
                out_list.append(dag_path)
        return

    num_shapes = dag_path.numberOfShapesDirectlyBelow()
    for idx in range(num_shapes):
        shape_dag = om.MDagPath(dag_path)
        shape_dag.extendToShape(idx)
        if shape_dag.hasFn(om.MFn.kMesh):
            fn_dag = om.MFnDagNode(shape_dag)
            if not fn_dag.isIntermediateObject:
                full_name = shape_dag.fullPathName()
                if full_name not in seen_set:
                    seen_set.add(full_name)
                    out_list.append(shape_dag)

def implicit_press(self, event, trs, axis, scrubber):
    self.multiply = 1
    if trs == 'translate':
        if self.var_invert_data[trs][axis]:
            self.multiply = -1
        self.var_base_sens = 0.1 * self.sensitivity[0]
    elif trs == 'rotate':
        if self.var_invert_data[trs][axis]:
            self.multiply = -1
        self.var_base_sens = 0.1 * self.sensitivity[1]
    elif trs == 'scale':
        self.var_base_sens = 0.1 * self.sensitivity[2]

    scrubber.setCursor(QtGui.QCursor(QtCore.Qt.CursorShape.BlankCursor))

    self.var_sub_value = 0.0
  
    self.var_start_value = cmds.getAttr(f'{self.var_target_jnt}.{trs}{axis}')
    self.mouse_global_pos = QtGui.QCursor.pos()
    self._accum_dx = 0

    was_enabled = cmds.undoInfo(query=True, stateWithoutFlush=True)
    if not self.undo_chunk_open and was_enabled:
        short_name = self.var_target_jnt.split('|')[-1]
        cmds.undoInfo(openChunk=True, chunkName=f'[CrazyBox]: {short_name}.{trs}{axis}')
        self.undo_chunk_open = True

    if scrubber.cursor().shape() != QtCore.Qt.BlankCursor:
        scrubber.setCursor(QtGui.QCursor(QtCore.Qt.BlankCursor))

def implicit_release(self, event, trs, axis, scrubber):
    try:
        QtGui.QCursor.setPos(self.mouse_global_pos)
        scrubber.unsetCursor()

        attr_path = f'{self.var_target_jnt}.{trs}{axis}'
        if cmds.objExists(attr_path):
            new_val = cmds.getAttr(attr_path)
            self.wid_lineEdit_cbt[trs][axis].setText(f'{new_val:.2f}')
            if self.sub_cbt_win:
                self.wid_scrubber_sub_cbt[trs][axis].setText(f'<<  {new_val:.3f}  >>')
            short_name = self.var_target_jnt.split('|')[-1]
            tmp_txt = f'# {short_name}.{trs}{axis}: {new_val:.3f}'
            print(tmp_txt)
            if self.copy_attr:
                copy_to_clipboard(tmp_txt)
    finally:
        if self.undo_chunk_open:
            cmds.undoInfo(closeChunk=True)
            self.undo_chunk_open = False

def implicit_move(self, event, trs, axis, scrubber):
    try:
        current_pos = QtGui.QCursor.pos()
        if current_pos == self.mouse_global_pos:
            return
        dx = current_pos.x() - self.mouse_global_pos.x()
        if dx == 0: return

        QtGui.QCursor.setPos(self.mouse_global_pos)
        self._accum_dx += dx

        current_time = time.perf_counter()
        if current_time - self.last_maya_time < 0.008:
            return
        self.last_maya_time = current_time
        step_dx = self._accum_dx
        self._accum_dx = 0


        modifiers = event.modifiers()
        has_ctrl = bool(modifiers & QtCore.Qt.KeyboardModifier.ControlModifier)
        has_shift = bool(modifiers & QtCore.Qt.KeyboardModifier.ShiftModifier)
        has_alt = bool(modifiers & QtCore.Qt.KeyboardModifier.AltModifier)

        if has_shift and not (has_ctrl or has_alt):
            modif = self.var_base_sens * self.modifier[0]
        elif has_ctrl and not (has_shift or has_alt):
            modif = self.var_base_sens * self.modifier[1]
        elif has_alt and not (has_ctrl or has_shift):
            modif = self.var_base_sens * self.modifier[2]
        else:
            modif = self.var_base_sens

        self.var_sub_value = round(self.var_sub_value + step_dx * modif * self.multiply, 5)
        new_val = self.var_start_value + self.var_sub_value
        if trs == 'scale' and new_val < 0.01:
            self.var_start_value = 0.01
            self.var_sub_value = 0.0
            new_val = 0.01

        cmds.setAttr(f'{self.var_target_jnt}.{trs}{axis}', new_val)
        if trs == 'rotate' and self.gizmo_root_h and self.gizmo_root_h.isValid() and self.gizmo_root_h.isAlive():
            try:
                if self.gizmo_plug:
                    self.gizmo_plug.setMAngle(om.MAngle(new_val, om.MAngle.kDegrees))
            except Exception as error:
                print(f'[CrazyBox #core-007]: {error}')
        elif trs == 'translate' and self.gizmo_root_h and self.gizmo_root_h.isValid() and self.gizmo_root_h.isAlive():
            try:
                val = self.var_sub_value + self.start_pose_gizmo
                if self.gizmo_plug:
                    self.gizmo_plug.setDouble(val)
            except Exception as error:
                print(f'[CrazyBox #core-008]: {error}')
        if current_time - self.last_ui_time < 0.02:
            return
        self.last_ui_time = current_time
        
        self.wid_lineEdit_cbt[trs][axis].setText(f'{new_val:.2f}')
        if self.sub_cbt_win:
            self.wid_scrubber_sub_cbt[trs][axis].setText(f'<<  {new_val:.3f}  >>')
    except Exception as error: 
        print(f'[CrazyBox #core-009]: {error}')

def gizmo_soft_kill(self):
    handle = self.gizmo_root_h
    if handle and handle.isValid() and handle.isAlive():
        try:
            dag_mod = om.MDagModifier()
            dag_mod.deleteNode(handle.object())
            dag_mod.doIt()
        except Exception as error:
            print(f'[CrazyBox #core-003]: {error}')

    self.gizmo_plug = None
    self.gizmo_X = None
    self.gizmo_Y = None
    self.gizmo_Z = None
    self.gizmo_curv_X = None
    self.gizmo_curv_Y = None
    self.gizmo_curv_Z = None
    self.gizmo_root = None
    self.gizmo_root_h = None
    self.gizmo_arrow = None

def gizmo_show(self, transform, axis, state=True):
    if self.gizmo_root_h and self.gizmo_root_h.isValid() and self.gizmo_root_h.isAlive():
        if state:
            if transform == 'rotate':
                tmp_gizmo = getattr(self, f'gizmo_{axis}', None)
                if tmp_gizmo:
                    self.gizmo_plug = om.MFnDagNode(tmp_gizmo).findPlug(f'rotate{axis}', False)
                om.MFnDagNode(self.gizmo_curv_X).findPlug('visibility', False).setBool(True)
                om.MFnDagNode(self.gizmo_curv_Y).findPlug('visibility', False).setBool(True)
                om.MFnDagNode(self.gizmo_curv_Z).findPlug('visibility', False).setBool(True)
                om.MFnDagNode(getattr(self, f'gizmo_curv_{axis}')).findPlug('template', False).setBool(False)
            else:
                om.MFnDagNode(getattr(self, f'gizmo_curv_{axis}')).findPlug('visibility', False).setBool(True)
                self.gizmo_plug = om.MFnDagNode(self.gizmo_arrow).findPlug(f'translate{axis}', False)
                self.start_pose_gizmo = self.gizmo_plug.asDouble()
        else:
            if transform == 'rotate':
                om.MFnDagNode(self.gizmo_curv_X).findPlug('visibility', False).setBool(False)
                om.MFnDagNode(self.gizmo_curv_Y).findPlug('visibility', False).setBool(False)
                om.MFnDagNode(self.gizmo_curv_Z).findPlug('visibility', False).setBool(False)
                om.MFnDagNode(getattr(self, f'gizmo_curv_{axis}')).findPlug('template', False).setBool(True)
            else:
                om.MFnDagNode(getattr(self, f'gizmo_curv_{axis}')).findPlug('visibility', False).setBool(False)
    
def gizmo(self, target_jnt, mode='rotate'):
    dag_fn = om.MFnDagNode()

    sel = om.MGlobal.getSelectionListByName(target_jnt)
    dag_path = sel.getDagPath(0)
    fn_xform = om.MFnTransform(dag_path)

    r_eMtx = om.MTransformationMatrix(dag_path.exclusiveMatrix()).rotation()
    p_rot = {'X': r_eMtx.x, 'Y': r_eMtx.y, 'Z': r_eMtx.z}

    jnt_iMtx = dag_path.inclusiveMatrix()
    pos_jnt = {'X': jnt_iMtx[12], 'Y': jnt_iMtx[13], 'Z': jnt_iMtx[14]}
    order_jnt = fn_xform.findPlug('rotateOrder', False).asInt()

    jnt_orient = {
        'X': fn_xform.findPlug('jointOrientX', False).asDouble(),
        'Y': fn_xform.findPlug('jointOrientY', False).asDouble(),
        'Z': fn_xform.findPlug('jointOrientZ', False).asDouble()
    }
    jnt_rotate = {
        'X': fn_xform.findPlug('rotateX', False).asDouble(),
        'Y': fn_xform.findPlug('rotateY', False).asDouble(),
        'Z': fn_xform.findPlug('rotateZ', False).asDouble()
    }
    grp_parent = dag_fn.create('transform', '_cbt_gizmo_parent_')
    
    self.gizmo_root_h = om.MObjectHandle(grp_parent)
    grp_arrow = dag_fn.create('transform', '_cbt_gizmo_arrow_', grp_parent)
    self.gizmo_arrow = grp_arrow

    dag_fn.setObject(grp_parent)
    for ax in ('X', 'Y', 'Z'):
        dag_fn.findPlug(f'translate{ax}', False).setDouble(pos_jnt[ax])
        dag_fn.findPlug(f'rotate{ax}', False).setDouble(p_rot[ax])

    grp_target = dag_fn.create('transform', '_cbt_gizmo_target_', grp_parent)
    dag_fn.setObject(grp_target)
    for ax in ('X', 'Y', 'Z'):
        dag_fn.findPlug(f'rotate{ax}', False).setDouble(jnt_orient[ax])

    #---- scale
    tmp_sc = 2
    panel = cmds.getPanel(withFocus=True)
    if panel and cmds.getPanel(typeOf=panel) != 'modelPanel':
        vis_panels = cmds.getPanel(visiblePanels=True) or []
        model_panels = [tmp_p for tmp_p in vis_panels if cmds.getPanel(typeOf=tmp_p) == 'modelPanel']
        panel = model_panels[0] if model_panels else None

    if panel:
        cam = cmds.modelEditor(panel, query=True, camera=True)
        is_ortho = cmds.camera(cam, query=True, orthographic=True)
        if not is_ortho:
            cam_path = om.MGlobal.getSelectionListByName(cam).getDagPath(0)
            m_cam = cam_path.inclusiveMatrix()
            dist_x = m_cam[12] - pos_jnt['X']
            dist_y = m_cam[13] - pos_jnt['Y']
            dist_z = m_cam[14] - pos_jnt['Z']
            dist = ((dist_x**2) + (dist_y**2) + (dist_z**2))**0.5
            tmp_sc = min(3.0 * dist / 100.0, 6.0)
    #-----
    if mode == 'translate':
        for ax in ('X', 'Y', 'Z'):
            tmp_cur = curv_arrow(ax, grp_arrow, tmp_sc)
            setattr(self, f'gizmo_curv_{ax}', tmp_cur)

    elif mode == 'rotate':
        orders_map = {
            0: ('Z', 'Y', 'X'), 1: ('X', 'Z', 'Y'), 2: ('Y', 'X', 'Z'),
            3: ('Y', 'Z', 'X'), 4: ('Z', 'X', 'Y'), 5: ('X', 'Y', 'Z')
        }
        curr_parent = grp_target
        for ax in orders_map[order_jnt]:
            tmp_gizmo = dag_fn.create('transform', f'_cbt_gizmo_{ax}_', curr_parent)
            dag_fn.setObject(tmp_gizmo)
            curr_parent = tmp_gizmo
            setattr(self, f'gizmo_{ax}', tmp_gizmo)
            setattr(self, f'gizmo_curv_{ax}', curv_circle(ax, tmp_gizmo, tmp_sc))
            rot_plug = om.MFnDagNode(tmp_gizmo).findPlug(f'rotate{ax}', False)
            rot_plug.setDouble(jnt_rotate[ax])

def curv_circle(axis, parent_mobj, scale):
    dag_fn = om.MFnDagNode()
    crv_transform = dag_fn.create('transform', '_cbt_gizmo_crv_', parent_mobj)
    om.MFnDagNode(crv_transform).findPlug('visibility', False).setBool(False)
    num_cvs = 8
    step = (2.0 * math.pi) / num_cvs
    r_adj = scale / math.cos(step / 2.0)

    pts = om.MPointArray()
    for i in range(num_cvs + 3):
        angle = (i % num_cvs) * step
        c = math.cos(angle) * r_adj
        s = math.sin(angle) * r_adj
        if axis == 'X':
            pts.append(om.MPoint(0.0, c, s))
        elif axis == 'Y':
            pts.append(om.MPoint(s, 0.0, c))
        elif axis == 'Z':
            pts.append(om.MPoint(c, s, 0.0))

    knots = om.MDoubleArray([float(i - 2) for i in range(num_cvs + 5)])

    crv_fn = om.MFnNurbsCurve()
    crv_shape = crv_fn.create(
        pts,
        knots,
        3,
        om.MFnNurbsCurve.kPeriodic,
        False,
        False,
        crv_transform)
    
    dag_fn.setObject(crv_transform)
    dag_fn.findPlug('visibility', False).setBool(False)
    dag_fn.findPlug('template', False).setBool(True)

    dag_fn.setObject(crv_shape)
    dag_fn.findPlug('alwaysDrawOnTop', False).setBool(True)
    dag_fn.findPlug('lineWidth', False).setFloat(3.0)
    dag_fn.findPlug('overrideEnabled', False).setBool(True)
    dag_fn.findPlug('overrideRGBColors', False).setBool(True)
    

    color_map = {
        'X': (1.0, 0.0, 0.0),
        'Y': (0.0, 1.0, 0.0),
        'Z': (0.0, 0.0, 1.0),
    }
    r, g, b = color_map.get(axis, (1.0, 1.0, 0.2))
    rgb_plug = dag_fn.findPlug('overrideColorRGB', False)
    rgb_plug.child(0).setFloat(r)
    rgb_plug.child(1).setFloat(g)
    rgb_plug.child(2).setFloat(b)

    return crv_transform

def curv_arrow(axis, parent_mobj, scale):
    dag_fn = om.MFnDagNode()
    crv_transform = dag_fn.create('transform', f'_cbt_arrow_{axis}_', parent_mobj)

    raw_pts = [
    (-1.3, 0.0, 0.0), (-0.85,  0.22, 0.0), (-1.3, 0.0, 0.0),
    (-0.85, -0.22, 0.0), (-1.3, 0.0, 0.0),
    (-0.85, 0.0,  0.22), (-1.3, 0.0, 0.0),
    (-0.85, 0.0, -0.22), (-1.3, 0.0, 0.0),

    (1.3, 0.0, 0.0),

    (0.85,  0.22, 0.0), (1.3, 0.0, 0.0),
    (0.85, -0.22, 0.0), (1.3, 0.0, 0.0),
    (0.85, 0.0,  0.22), (1.3, 0.0, 0.0),
    (0.85, 0.0, -0.22), (1.3, 0.0, 0.0),
    ]

    pts = om.MPointArray([om.MPoint(x*scale , y*scale, z*scale) for x, y, z in raw_pts])
    knots = om.MDoubleArray([float(i) for i in range(len(raw_pts))])

    crv_shape = om.MFnNurbsCurve().create(
        pts,
        knots,
        1,
        om.MFnNurbsCurve.kOpen,
        False,
        False,
        crv_transform
    )

    tf_fn = om.MFnTransform(crv_transform)
    if axis == 'Y':
        tf_fn.setRotation(om.MEulerRotation(0.0, 0.0, math.radians(90.0)), om.MSpace.kTransform)
    elif axis == 'Z':
        tf_fn.setRotation(om.MEulerRotation(0.0, math.radians(-90.0), 0.0), om.MSpace.kTransform)

    dag_fn.setObject(crv_transform)
    dag_fn.findPlug('visibility', False).setBool(False)

    dag_fn.setObject(crv_shape)
    dag_fn.findPlug('alwaysDrawOnTop', False).setBool(True)
    dag_fn.findPlug('lineWidth', False).setFloat(3.0)
    dag_fn.findPlug('overrideEnabled', False).setBool(True)
    dag_fn.findPlug('overrideRGBColors', False).setBool(True)

    color_map = {
        'X': (1.0, 0.0, 0.0),
        'Y': (0.0, 1.0, 0.0),
        'Z': (0.0, 0.0, 1.0),
    }
    r, g, b = color_map.get(axis, (1.0, 1.0, 0.2))
    rgb_plug = dag_fn.findPlug('overrideColorRGB', False)
    rgb_plug.child(0).setFloat(r)
    rgb_plug.child(1).setFloat(g)
    rgb_plug.child(2).setFloat(b)

    return crv_transform

def notepad_calculate(line):
    tmp_line = line.replace(',', '.').replace(' ', '')
    if not tmp_line: return None

    if len(tmp_line) < 3:
        return None
        
    if tmp_line[0] in (')', '/', '*', '+'):
        return None
    if tmp_line[-1] in ('/', '*', '+', '-', '('):
        return None

    if tmp_line[0] in ('-', '.'):
        if tmp_line[1] in ('/', '*', '+', '-') or tmp_line[0] == tmp_line[1]:
            return None
        
        
    for smb in tmp_line:
        if smb not in ('0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 
                       '/', '*', '+', '-', '.', '(', ')'):
            return None
        
    mp_line_chk = tmp_line[1:]
        
    if not any(smb in ('/', '*', '+', '-') for smb in mp_line_chk):
        return None

    if '**' in tmp_line or '//' in tmp_line:
        cmds.warning(f'[CrazyBox]: Operator "**" or "//" is not supported in "{line.strip()}"')
        return None
    
    try:
        value = eval(tmp_line, {"__builtins__": None}, {})
        if tmp_line == str(value):
            return None

        value = round(value, 8)
        return value
    except Exception as error:
        cmds.warning(f'[CrazyBox #core-004]: {line}: {error}')
        return None

def notepad_setAttr(self, note_pad):
    line = note_pad.textCursor().block().text().strip()

    if not line.startswith("#") or "." not in line or ":" not in line:
        return

    try:
        clean_line = line[1:].strip()
        attr_path, val_str = clean_line.split(":", 1)
        
        attr_path = attr_path.strip()
        node, attr = attr_path.split(".", 1)

        trs, axis = (attr[:-1], attr[-1]) if attr[-1] in ('X', 'Y', 'Z') else (attr, None)
        if trs not in ('rotate', 'translate', 'scale'):
            return
        try:
            val = [float(val_str.strip())] if axis else [float(vl.strip()) for vl in val_str.split(',')]
        except ValueError as error:
            cmds.warning(f"[CrazyBox]: Wrong value '{val_str.strip()}' for '{attr}' ({error})")
            return
        if not axis and len(val) != 3:
            cmds.warning(f"[CrazyBox]: Wrong value '{val_str.strip()}'")
            return

        txt_val = f'{val[0]}' if axis else f'{val[0]}, {val[1]}, {val[2]}'

        matches = cmds.ls(node) or []
        if len(matches) != 1:
            msg = f"Multiple joints found with name '{node}': {matches}" if len(matches) > 1 else f"Joint '{node}' not found in scene"
            cmds.warning(f"[CrazyBox]: {msg}")
            return
        
        full_attr = f"{matches[0]}.{attr}"
        if not cmds.objExists(full_attr):
            return
        if not cmds.getAttr(full_attr, settable=True):
            cmds.warning('some axis is locked')
            return

        with db.CrazyBox_Undo(f'notepad: {attr_path}: {txt_val}'):
            cmds.setAttr(full_attr, *val)

            if self.var_target_jnt and self.var_target_jnt.split("|")[-1] == node:
                axis_map = axis if axis else ('X', 'Y', 'Z')
                for indx, tmp_axis in enumerate(axis_map):
                    value = val[indx]
                    self.wid_lineEdit_cbt[trs][tmp_axis].setText(f'{value:.2f}')
                    if self.sub_cbt_win:
                        self.wid_scrubber_sub_cbt[trs][tmp_axis].setText(f'<<  {value:.3f}  >>')

            cursor = note_pad.textCursor()
            cursor.movePosition(QtGui.QTextCursor.MoveOperation.StartOfBlock)
            cursor.movePosition(QtGui.QTextCursor.MoveOperation.EndOfBlock, QtGui.QTextCursor.MoveMode.KeepAnchor)
            note_pad.setTextCursor(cursor)
            
    except Exception as e:
        cmds.warning(f"[CrazyBox]: Unexpected error: {e}")

#----------# mini me #----------#

def toggle_opacity(self, event, key):
    if key == 'sub':
        can_opacity = self.sub_opacity
        target = self.sub_cbt_win
        opacity_anim = self.opacity_anim
    elif key == 'note':
        can_opacity = self.notepad_opacity
        target = self.notepad_cbt
        opacity_anim = self.notepad_opacity_anim

    if not can_opacity:
        current_opacity = target.windowOpacity()
        if event == 'enter':
            opacity_anim.stop()
            opacity_anim.setStartValue(current_opacity)
            opacity_anim.setEndValue(1.0)
            opacity_anim.start()
            
        elif event == 'leave':
            opacity_anim.stop()
            opacity_anim.setStartValue(current_opacity)
            opacity_anim.setEndValue(0.4)
            opacity_anim.start()

def cbt_cmd(self, func, *args, **kwargs):
    def _cmd(*maya_args):
        return func(self, *args, **kwargs)
    
    _cmd.__module__ = ''
    title = func.__name__.removeprefix('cbt_').replace('_', ' ')
    details = [str(a) for a in args] + [f'{k}_{v}' for k, v in kwargs.items()]
    _cmd.__name__ = f'[CrazyBox]: {title} {details}'

    return _cmd