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
from maya import cmds
#from maya import mel
from PySide6 import QtCore, QtGui, QtWidgets
import maya.api.OpenMaya as om

import cbt_db as db
import cbt_core as core

#main_app = None 

#----------# save/clear/act/reset #----------#
#region save/clear/act/reset
def save_to_slot(self, slot_index): 
    full_jnt_name = ''
    selected = cmds.ls(selection=True, type='joint', long=True)
    if not self.f_check_db(): return
    with db.CrazyBox_Undo(f'save action (slot {slot_index +1})'):
        if selected:
            cmds.select(clear=True)
            full_jnt_name = selected[0]
        else:
            if self.art_save:
                art_cntx = core.cntx_check(self)
                full_jnt_name = core.art_save_experimental(self, art_cntx)

        if not full_jnt_name and self.var_slots_jnt[slot_index]:
            if not cmds.objExists(self.var_slots_jnt[slot_index]):
                with db.CrazyBox_No_Undo():
                    clear_slot(self, slot_index)
                return
            if self.re_save:
                core.update_slot(self, 'slot', self.var_slots_jnt[slot_index], slot_index)
                return
            
        if not full_jnt_name:
            cmds.warning(f'{self.txt_no_select}')
            return
        
        if slot_index == self.var_target_index:
            if full_jnt_name == self.var_target_jnt:
                if self.re_save:
                    core.update_slot(self, 'slot', full_jnt_name, slot_index)
                    return
                return
            else:
                core.update_target(self, 'clear')
            
        for idx in range(self.var_sizeArrBtn):
            if full_jnt_name == self.var_slots_jnt[idx]:
                if idx != slot_index:
                    if full_jnt_name == self.var_target_jnt:
                        if self.new_re_save:
                            core.update_target(self, 'set', full_jnt_name, slot_index)
                        else:
                            return
                    if self.new_re_save:
                        if self.re_save:
                            core.update_slot(self, 'slot', full_jnt_name, slot_index)
                        else:
                            core.update_slot(self, 'no_save', full_jnt_name, index=slot_index, oldIdx=idx)

                        core.update_slot(self, 'clear', index=idx)
                        return
                    else:
                        active_slot(self, idx)
                        return
                elif self.re_save:
                    core.update_slot(self, 'slot', full_jnt_name, slot_index)
                return

        core.update_slot(self, 'slot', full_jnt_name, slot_index)

def clear_slot(self, slot_index):
    if slot_index == -1: return
    indexMap = range(self.var_sizeArrBtn) if slot_index == 99 else [slot_index]
    tmp_txt = f'clear slot: {slot_index +1}' if slot_index != 99 else 'clear slots'
    if not self.f_check_db(): return
    with db.CrazyBox_Undo(tmp_txt):
        for idx in indexMap:
            if self.clear_reset:
                if self.var_slots_jnt[idx] and cmds.objExists(self.var_slots_jnt[idx]):
                    db.get(self, 'slot', idx, self.var_slots_jnt[idx])

            if idx == self.var_target_index:
                core.update_target(self, 'clear')

            core.update_slot(self, 'clear', index=idx)

def active_slot(self, slot_index, can_save=False):
    if not self.f_check_db(): return
    tmp_jnt = self.var_slots_jnt[slot_index]
    if can_save:
        if not tmp_jnt:
            save_to_slot(self, slot_index)
            return

    if tmp_jnt: 
        if not cmds.objExists(tmp_jnt):
            with db.CrazyBox_No_Undo():
                clear_slot(self, slot_index)
            return
        
        if tmp_jnt == self.var_target_jnt:
            core.camera_jnt_focus_default(self, tmp_jnt, True, False)
        else:
            with db.CrazyBox_Undo(f'activate slot {slot_index +1}'):
                core.update_target(self, 'set', tmp_jnt, slot_index)
                core.camera_jnt_focus_default(self, tmp_jnt, impact=False)
                if self.copy_past_act:
                    core.copy_name(self.var_target_jnt)

def reset_slot(self, slot_index, trs=''):
    if not self.f_check_db(): return
    if slot_index == -1:
        return
    indexMap = range(self.var_sizeArrBtn) if slot_index == 99 else [slot_index]
    tmp_txt = f'reset slot: {slot_index +1}' if slot_index != 99 else 'reset slots'
    with db.CrazyBox_Undo(tmp_txt):
        for index in indexMap:
            tmp_jnt = self.var_slots_jnt[index]
            if tmp_jnt:
                if cmds.objExists(tmp_jnt):
                    db.get(self, 'slot', index, tmp_jnt, trs)
                    if index == self.var_target_index:
                        db.set(self, 'target', index, self.var_target_jnt)
                        core.start_pose_update(self)
                        core.reset_sp_axis(self, 'all','all')
                else:
                    with db.CrazyBox_No_Undo():
                        if tmp_jnt == self.var_target_jnt:
                            core.update_target(self, 'clear')
                        core.update_slot(self, 'clear', index=index)
                    return
#endregion
#------------------------------------------#

def hierarchy(self, mode='set'):
    if not self.f_check_db(): return
    tmp_root = None
    if mode == 'set':
        selected = cmds.ls(selection=True, type='joint', long=True)
        if selected: 
            tmp_root = selected[0]
            state = False
            short_name = tmp_root.split('|')[-1]
            txt = f'set root: {short_name}'
            if tmp_root == self.var_root_jnt:
                state = not self.flag_hierarchy
                hierarchy_toggle(self, state)
                return
        elif self.var_root_jnt:
            state = not self.flag_hierarchy
            hierarchy_toggle(self, state)
            return
        else:
            cmds.warning(f'{self.txt_no_select}')
            return
    elif mode == 'clear':
        if self.var_root_jnt:
            tmp_root = ''
            short_name = self.var_root_jnt.split('|')[-1]
            txt = f'clear root {short_name}'
            state = False
        else: return
    with db.CrazyBox_Undo(txt):
        if tmp_root:
            cmds.select(clear=True)

        if state != self.flag_hierarchy:
            hierarchy_toggle(self, state)
            
        core.setText(self, 'hi', tmp_root)
        db.set(self, 'root_jnt', value=tmp_root)
        self.var_root_jnt = tmp_root

def hierarchy_toggle(self, state):
    if not self.f_check_db() or not self.var_root_jnt:
        self.flag_hierarchy = False
    else:
        self.flag_hierarchy = state

    wid_check = self.wid_trs_hi_check_box    
    wid_check.blockSignals(True)
    wid_check.setChecked(self.flag_hierarchy)
    wid_check.blockSignals(False)
    
    tmp_ui_btn = 'active' if self.flag_hierarchy else 'full'
    core.update_ui_btn(self, 'hi', tmp_ui_btn)
        
    if self.var_root_jnt and cmds.objExists(self.var_root_jnt):
        with db.CrazyBox_Undo('hide/show hierarchy'):
            if self.flag_hierarchy:
                self.var_cached_root = self.var_root_jnt

            target_style = 2 if self.flag_hierarchy else 0

            if self.var_cached_root and cmds.objExists(self.var_cached_root):
                sel = om.MSelectionList()
                sel.add(self.var_cached_root)

                dag_it = om.MItDag(om.MItDag.kDepthFirst, om.MFn.kJoint)
                dag_it.reset(sel.getDagPath(0), om.MItDag.kDepthFirst, om.MFn.kJoint)

                while not dag_it.isDone():
                    fn_dep = om.MFnDependencyNode(dag_it.currentItem())
                    plug = fn_dep.findPlug('drawStyle', False)

                    if not plug.isLocked and plug.asShort() != target_style:
                        try:
                            cmds.setAttr(f'{dag_it.fullPathName()}.drawStyle', target_style)
                        except RuntimeError as error:
                            print(f'[CrazyBox #actn-001]: {error}')
                    dag_it.next()

            if self.flag_hierarchy:
                for slot_jnt in self.var_slots_jnt:
                    if slot_jnt and cmds.objExists(slot_jnt):
                        if cmds.getAttr(f'{slot_jnt}.drawStyle') != 0:
                            try:
                                cmds.setAttr(f'{slot_jnt}.drawStyle', 0)
                            except RuntimeError as error:
                                print(f'[CrazyBox #actn-002]: {error}')

    else:
        self.var_root_jnt = ''
        db.set(self, 'root_jnt', value='')
        core.update_ui_btn(self, 'hi', 'full')

#----------# button slot action #----------#
#region base button
def button_base_press(self, mode, btn, event, index=None):
    if event.button() == QtCore.Qt.MouseButton.LeftButton:
        btn.setDown(True)
        if mode == 'hierarchy':
            hierarchy(self)
        elif mode == 'header':
            menu_heder(self, btn)
        elif mode == 'tab_slot':
            active_slot(self, index, True)
        elif mode == 'msg_pos':
            pass
    elif event.button() == QtCore.Qt.MouseButton.RightButton:
        btn.setDown(True)
        if mode == 'hierarchy':
            hierarchy(self, mode='clear')
        elif mode == 'header':
            reset_slot(self, self.var_target_index)
        elif mode == 'tab_slot':
            if self.slot_menu:
                menu_RMB(self, btn, index)
            else:
                if self.art_select:
                    art_cntx = core.cntx_check(self)
                    core.art_select(self.var_slots_jnt[index], art_cntx)
                if self.copy_past:
                    core.copy_name(self.var_slots_jnt[index])   
        
def button_base_release(self, mode, btn, event):
    if event.button() in (QtCore.Qt.MouseButton.LeftButton, QtCore.Qt.MouseButton.RightButton):
        self.menu_header_flag = True
        btn.setDown(False)

def button_base_move(self, mode, btn, event):
    QtWidgets.QPushButton.mouseMoveEvent(btn, event)
#endregion

#----------# popup button menu #----------#
#region popup menu
def menu_RMB(self, button, index):
    art_cntx = core.cntx_check(self)
    tmp_jnt = self.var_slots_jnt[index]
    selected = cmds.ls(selection=True, type='joint', long=True) 
    pos=QtGui.QCursor.pos()
    menu = QtWidgets.QMenu(button)

    action_influence = menu.addAction("Select influence")
    action_copy = menu.addAction("Copy name")
    action_copy_attr = menu.addAction("Copy attributes")
    action_select = menu.addAction("Select joint")
    
    menu.addSeparator()

    action_reset = menu.addAction("Reset Jnt")
    action_save = menu.addAction("Save")
    action_clear = menu.addAction("Clear slot")

    if art_cntx and self.art_select:
        action_influence.setEnabled(True)
    else:
        action_influence.setEnabled(False)

    if (art_cntx and self.art_save) or self.re_save or selected:
        action_save.setEnabled(True)
    else:
        action_save.setEnabled(False)
    
    selected_action = menu.exec(pos)

    if selected_action == action_influence:
        core.art_select(tmp_jnt, art_cntx)

    elif selected_action == action_select:
        cmds.select(f'{tmp_jnt}')

    elif selected_action == action_copy:
        core.copy_name(tmp_jnt)

    elif selected_action == action_copy_attr:
        core.copy_attr_to_clipboard(self, self.var_slots_jnt[index])

    elif selected_action == action_reset:
        reset_slot(self, index)

    elif selected_action == action_clear:
        clear_slot(self, index)

    elif selected_action == action_save:
        save_to_slot(self, index)
    button.setDown(False)
    menu.deleteLater()

def menu_xyz(self, button, m_key, k_key, mode='sub'):
    pos=QtGui.QCursor.pos()
    menu = QtWidgets.QMenu(button)
    menu.setObjectName('_sub_menu_xyz_')
    self.sub_menu_xyz = menu

    action_X = menu.addAction('X')

    action_Y = menu.addAction('Y')
    action_Z = menu.addAction('Z')
    
    selected_action = menu.exec(pos)

    if selected_action == action_X:
        implict_label(self, k_key, m_key, 'X')
    
    elif selected_action == action_Y:
        implict_label(self, k_key, m_key, 'Y')

    elif selected_action == action_Z:
        implict_label(self, k_key, m_key, 'Z')

    menu.deleteLater()
    self.sub_menu_xyz = None
    if mode == 'sub':
        self.sub_event_leave()

def menu_heder(self, button):
    if not self.menu_header_flag:
        return

    valid_indices = []
    for idx in range(self.var_sizeArrBtn):
        if self.var_slots_jnt[idx]:
            valid_indices.append(idx)

    if not valid_indices:
        return

    pos = QtGui.QCursor.pos()
    menu = QtWidgets.QMenu(button)
    menu.setObjectName('_header_menu_')
    self.menu_header_flag = False
    px_14 = round(14 * self.sf + 0.01)
    px_2 = round(2 * self.sf + 0.01)
    tmp_style = f'''QMenu::item {{font-size: {px_14}px; 
                            margin: {px_2}px 0px;}}'''
    menu.setStyleSheet(tmp_style)

    actions = {}
    for idx in valid_indices:
        if idx != self.var_target_index:
            text = self.var_slots_jnt[idx].split('|')[-1]
            act = menu.addAction(text)
            actions[act] = idx

    if self.var_target_jnt:
        action_reset = menu.addAction(' - clear active -')

    selected_action = menu.exec(pos)

    if selected_action in actions:
        active_slot(self, actions[selected_action])

    elif self.var_target_jnt and selected_action == action_reset:
        with db.CrazyBox_Undo(f'clear {self.var_target_jnt}'):
            self.f_check_db()
            core.update_target(self, 'clear')

    button.setDown(False)
    menu.deleteLater()
    QtCore.QTimer.singleShot(0, lambda: setattr(self, 'menu_header_flag', True))

def msg_postion_menu(self, button):
    pos=QtGui.QCursor.pos()
    menu = QtWidgets.QMenu(button)
    menu.setObjectName('_msg_pos_menu_')

    key_pos_map = ('topLeft', 'topCenter', 'topRight', 'midLeft', 'midCenter', 'midCenterTop', 
                   'midCenterBot', 'midRight', 'botLeft', 'botCenter', 'botRight')
    
    msg_pos_action = {}
    for tmp_key in key_pos_map:
        msg_pos_action[tmp_key] = menu.addAction(tmp_key)

    selected_action = menu.exec(pos)

    for tmp_key in key_pos_map:
        if selected_action == msg_pos_action[tmp_key]:
            self.msg_pos = tmp_key
            button.setText(tmp_key)

    menu.deleteLater()


#endregion

#----------# scrubber action #----------#
#region scrubber
def scrubber_press(self, event, trs, axis, scrubber):
    event.accept()
    self._agent_47_ = True
    if not self.var_target_jnt:
        return
    
    if not cmds.objExists(self.var_target_jnt):
        clear_slot(self, self.var_target_index)
        return

    event_button = event.button()
    if event_button == QtCore.Qt.MouseButton.LeftButton:
        if self.press_RMB or self.press_MMB: return
        self.press_LMB = True
        if self.cbt_gizmo and trs != 'scale':
            core.gizmo(self, self.var_target_jnt, mode=trs, )
            core.gizmo_show(self, trs, axis)
        core.implicit_press(self, event, trs, axis, scrubber)
        self.wid_scrubber = scrubber
        scrubber.setDown(True)

    elif event_button == QtCore.Qt.MouseButton.RightButton:
        if self.press_LMB or self.press_MMB: return
        if cmds.getAttr(f'{self.var_target_jnt}.{trs}{axis}') == self.var_startPose[trs][axis]:
            return
        self.press_RMB = True
        reset_manipul(self, trs, axis)
        self.wid_scrubber = scrubber
        scrubber.setDown(True)

def scrubber_release(self, event, trs, axis, scrubber):
    event.accept()
    event_button = event.button()
    if event_button == QtCore.Qt.MouseButton.LeftButton and self.press_LMB:
        self.press_LMB = False
        scrubber.setDown(False)
        if self.var_target_jnt:
            core.implicit_release(self, event, trs, axis, scrubber)
            core.gizmo_soft_kill(self)
        self.wid_scrubber = None

    elif event_button == QtCore.Qt.MouseButton.RightButton and self.press_RMB:
        self.press_RMB = False
        self.wid_scrubber = None
        scrubber.setDown(False)
    
def scrubber_move(self, event, trs, axis, scrubber):
    if not self.var_target_jnt:
        event.accept()
        return
    
    if self.press_LMB and (event.buttons() & QtCore.Qt.MouseButton.LeftButton):
        if self.press_RMB or self.press_MMB: return
        core.implicit_move(self, event, trs, axis, scrubber)
        event.accept()
    else:
        QtWidgets.QPushButton.mouseMoveEvent(scrubber, event)
#endregion
#------------------------------------------#

#region invert/reset/field
def invert_data(self, state=None, trs=None, axis=None):
    checkMap = [self.wid_invert_chck[trs][axis], self.wid_invert_sub_chck[trs][axis]]
    self.var_invert_data[trs][axis] = state
    db.set(self, 'invert', value=state, trs=trs, axis=axis)
    for wid_check in checkMap:
        if wid_check:
            wid_check.blockSignals(True)
            wid_check.setChecked(state)
            wid_check.blockSignals(False)

def reset_manipul(self, trs, axis):
    trsMap = ('translate', 'rotate', 'scale') if trs == 'all' else [trs]
    axisMap = ('X', 'Y', 'Z') if axis=='all' else [axis]
    can_copy = 'all' not in (trs, axis)
    txt_axis = axis if axis != 'all' else ''
    tmp_txt = f'reset: {trs}{txt_axis}' if trs != 'all' else f'reset: {trs}'

    with db.CrazyBox_Undo(tmp_txt):
        for tmp_trs in trsMap:
            tmp_val = 1.0 if tmp_trs == 'scale' else 0.0
            for tmp_axis in axisMap:
                if self.var_target_jnt:
                    tmp_val = self.var_startPose[tmp_trs][tmp_axis]
                    cmds.setAttr(f'{self.var_target_jnt}.{tmp_trs}{tmp_axis}', tmp_val)
                core.reset_sp_axis(self, tmp_trs, tmp_axis, tmp_val, can_copy)

def field_commit(self, trs, axis):
    def_val = 1.0 if trs == 'scale' else 0.0
    target_jnt = self.var_target_jnt or ''
    line_edit = self.wid_lineEdit_cbt[trs][axis]

    if not target_jnt:
        line_edit.setText(f'{def_val:.2f}')
        return
    
    if not cmds.objExists(target_jnt):
        clear_slot(self, self.var_target_index)
        line_edit.setText(f'{def_val:.2f}')
        return


    tmp_value = cmds.getAttr(f'{target_jnt}.{trs}{axis}')
    if line_edit.text() == f'{tmp_value:.2f}':
        return
    
    user_val = core.f_float(line_edit.text())
    
    if trs == 'scale':
        if user_val == 0.0: user_val = 1.0
        user_val = max(0.01, user_val)
    short_name = target_jnt.split('|')[-1]
    with db.CrazyBox_Undo(f'{short_name}.{trs}{axis} {user_val}'):
        line_edit.setText(f'{user_val:.2f}')
        cmds.setAttr(f'{target_jnt}.{trs}{axis}', user_val)
        if self.sub_cbt_win:
            self.wid_scrubber_sub_cbt[trs][axis].setText(f'<<  {user_val:.3f}  >>')
        print(f'# {short_name}.{trs}{axis}: {user_val:.2f}')

def text_field(self, cntx_name=None):
    tmp_key=f'{cntx_name}'
    text_edit = self.checkbox_mode_map[tmp_key][2]
        
    if not text_edit.text():
        return
    val = text_edit.text()

    setattr(self, tmp_key, str(val))
    text_edit.setPlaceholderText(str(val))

    text_edit.blockSignals(True)
    text_edit.clear()
    text_edit.blockSignals(False)

def text_key(self, key_name=None):
    tmp_key=f'{key_name}_key'
    flag_ok = True
    text_edit = self.checkbox_mode_map[tmp_key][2]
        
    if not text_edit.text():
        return
    val = text_edit.text()

    for chek_key in ('popUp_key', 'focus_key', 'translate_key', 'rotate_key'):
        if chek_key != tmp_key and getattr(self, chek_key) == val:
            flag_ok = False
            break

    if flag_ok:
        setattr(self, tmp_key, val)
        text_edit.setPlaceholderText(val)
        core.hotkey_settings(self, key_name)
        txt_map = {'popUp': 'Mrk. menu','focus': 'Fit View','translate': 'i. Translate','rotate': 'i. Rotate'}
        t_text = f'{txt_map[key_name]} ( {val} )'
        tmp_label = self.checkbox_mode_map[f'{key_name}_chk'][3]
        if tmp_label:
            tmp_label.setText(t_text)

    text_edit.blockSignals(True)
    text_edit.clear()
    text_edit.blockSignals(False)

#region sens/modif/implict
def sens_settings_edit(self, s_type, s_name, index):
    if s_type == 'modifier':
        float_edite = self.wid_modif[s_name]

    elif s_type == 'sensitivity':
        float_edite = self.wid_sens[s_name]

    tmp_value = core.f_float(float_edite.text())
    if tmp_value < 0: tmp_value = 0.0
    getattr(self, s_type)[index] = tmp_value
    float_edite.setText(f'{tmp_value:.3f}')

def implict_label(self, trs, m_key, axis):
    setattr(self, f'{trs}_{m_key}', axis)
    self.wid_implicit_btn[trs][m_key].setText(axis)
    if self.sub_cbt_win:
        self.wid_imp_label[trs][m_key].setText(f'{m_key}: {axis}')

#region camera
def camera_test(self):
    target_jnt = self.var_target_jnt if (self.var_target_jnt and cmds.objExists(self.var_target_jnt)) else ''
    if not target_jnt:
        selected = cmds.ls(selection=True, long=True, type='joint') or []
        if selected:
            target_jnt = selected[0]
    if target_jnt:
        core.camera_jnt_focus_default(self, target_jnt, True, False)

def cam_settings_slider(self, val='', mode='offset', act='edite'):
    if mode == 'ff':
        slider = self.wid_camera_fit
        field = self.wid_cam_fitF_lineEdite
        db_name = 'cam_fitf'
        t_min = 0.1
        t_max = 1.0
    elif mode == 'offset':
        slider = self.wid_camera_offset
        field = self.wid_cam_offset_lineEdite
        db_name = 'cam_offset'
        t_min = 2.5
        t_max = 30.0
    elif mode == 'speed':
        field = self.wid_cam_speed_lineEdite
        slider = None
        db_name = 'cam_speed'
        t_min = 0.01
        t_max = 5

    if act in ('press', 'edite'):
        self.tmp_value = getattr(self, db_name)

    if act == 'edite':
        user_val = core.f_float(field.text())
        user_val = max(t_min, min(user_val, t_max))

        if user_val == self.tmp_value:
            return
        field.setText(f'{user_val:.2f}')

        if slider:
            slider.blockSignals(True)
            slider.setValue(int(round(user_val * 100)))
            slider.blockSignals(False)
        
        setattr(self, db_name, user_val)
        if db_name == 'cam_speed': 
            cmds.optionVar(floatValue=('totalAnimateRollTime', user_val))
    else:
        if act == 'drag':
            current_time = time.perf_counter()
            if current_time - self.last_maya_time < 0.008:
                return
            self.last_maya_time = current_time

            real_val = val / 100.0
            field.setText(f'{real_val:.2f}')
            self.tmp_value = real_val
        if act == 'release':
            
            setattr(self, db_name, self.tmp_value)
            self.tmp_value = None

def fit_view(self, impact=True):
    tmp_target = None
    impact_loc = None
    self.tmp_return = True

    selected = cmds.ls(selection=True, long=True) or []
    select_array = len(selected) if selected else 0
    art_cntx = core.cntx_check(self) 

    if impact and art_cntx:
        impact_loc = core.impact(self)
        tmp_target = impact_loc

    if not tmp_target and self.focus_jnt_first:
        if art_cntx:
            if art_cntx != 'sculpt':
                tmp_target = core.art_save_experimental(self, art_cntx)

        elif select_array == 1 and cmds.objectType(selected[0]) == 'joint':
            tmp_target = selected[0]

    if not tmp_target and self.var_target_jnt:
        block_target = (self.focus_alt and self.focus_jnt_first and select_array > 0 and not art_cntx)
        if not block_target and cmds.objExists(self.var_target_jnt):
            tmp_target = self.var_target_jnt

    if tmp_target:
        core.camera_jnt_focus_default(self, target_jnt=tmp_target, force_focus=True, impact=impact_loc)

    elif self.focus_alt:
        cmds.viewFit(animate=self.cam_anim, fitFactor=self.cam_fitf, center=False)
    else:
        self.tmp_return = False

#----------# mini me action #----------#
#region sub action
def sub_show_cbt(self):
    if self.sub_cbt_win:
        try:
            self.sub_cbt_win.close()
        except Exception as error:
            print(f'[CrazyBox #actn-003]: {error}')
        self.sub_cbt_win = None
    self._sub_cbt_()

def sub_header(self, mode='enter', wid=None):
    if mode == 'enter':       
        tmp_hover = f'''QLabel {{color: #FFFFFF;}}'''
    elif mode == 'leave':
        tmp_hover = f'''QLabel {{color: #BDBDBD;}}'''
    elif mode == 'press':
        tmp_hover = f'''QLabel {{color: #BDBDBD; padding-top: {2*self.sf}px;}}'''
    elif mode == 'release':
        tmp_hover = f'''QLabel {{color: #FFFFFF; }}'''
    wid.setStyleSheet(tmp_hover)
#endregion
#----------# marking menu action #----------#
#region Marking menu

def cbt_marking_menu(self, mode, index=None):
    #self = main_app
    #if main_app is None: return

    if mode == 'act_rmb':
        tmp_target = self.var_slots_jnt[index]
        art_cntx = core.cntx_check(self)
        core.art_select(tmp_target, art_cntx)

    elif mode == 'act':
        active_slot(self, index, can_save=True)

    elif mode == 'clear':
        clear_slot(self, index)

    elif mode == 'clear_act':
        with db.CrazyBox_Undo('clear active slot'):
            self.f_check_db()
            core.update_target(self, 'clear')

    elif mode == 'reset_trs':
        reset_slot(self, self.var_target_index)

    elif mode == 'copy_name':
        selected = cmds.ls(selection=True, type='joint', long=True)
        tmp_target = selected[0] if selected else self.var_target_jnt
        if tmp_target:
            core.copy_name(tmp_target)

    elif mode == 'copy_attr':
        selected = cmds.ls(selection=True, type='joint', long=True)
        tmp_target = selected[0] if selected else self.var_target_jnt
        if tmp_target:
            core.copy_attr_to_clipboard(self, tmp_target)

    elif mode == 'hierarchy':
        # index here is a FLAG, not a slot number:
        #   1 = regular click  -> toggle/set hierarchy
        #   0 = optionBox click -> clear root
        if index: 
            hierarchy(self)
        else:
            hierarchy(self, mode='clear')
    elif mode == 'cam_offset':
        self.cam_offset = index
        self.wid_cam_offset_lineEdite.setText(f'{index:.2f}')
        self.wid_camera_offset.blockSignals(True)
        self.wid_camera_offset.setValue(index * 100)
        self.wid_camera_offset.blockSignals(False)
        core.camera_jnt_focus_default(self, self.var_target_jnt, True, False)

    elif mode in ('mini_me', 'note_pad'):
        if mode == 'mini_me':
            width = 310 * self.sf
        elif mode == 'note_pad':
            width = self.notepad_size[0]

        mouse_pos = QtGui.QCursor.pos()
        height = 30 * self.sf
        target_x = mouse_pos.x() - (width / 2)
        target_y = mouse_pos.y() - height

        screen = QtWidgets.QApplication.screenAt(mouse_pos)
        if screen:
            screen_geo = screen.geometry()
            target_x = max(screen_geo.left(), min(target_x, screen_geo.right() - width))
            target_y = max(screen_geo.top(), min(target_y, screen_geo.bottom() - height))

        if mode == 'mini_me':
            self.sub_pos = (int(target_x), int(target_y))
            print(self.sub_pos)
            sub_show_cbt(self)
        elif mode == 'note_pad':
            self.notepad_pos = (int(target_x), int(target_y))
            notepad_show_cbt(self)

    elif mode in ('cam_focus', 'cam_hi', 'cam_slide', 'cam_anim', 
                'local_axis', 'display_layer', 
                'popUp_chk', 'popUp_cntx',
                'focus_chk', 'focus_jnt_first', 'focus_cntx', 'focus_alt',
                'translate_cntx', 'translate_chk',
                'rotate_cntx', 'rotate_chk', 
                'cbt_msg', 'cbt_gizmo',
                ):
        state = getattr(self, mode)
        toggle_settings_checkbox(self, mode, not state)

def cbt_mm_check(self, *event):
    self.popup_show = True
    def timer():
        for wid in QtWidgets.QApplication.topLevelWidgets():
            if wid.objectName() == 'markingMenuWindow' and wid.isVisible():
                wid.destroyed.connect(lambda: cbt_mm_chek_mouse_pos(self))
                break
    QtCore.QTimer.singleShot(75, timer)

def cbt_mm_chek_mouse_pos(self):
    global_pos = QtGui.QCursor.pos()
    widget = QtWidgets.QApplication.widgetAt(global_pos)
    if not widget or widget.objectName() not in ('_cbt_fake_panel_', '_fake_panel_wid_'):
        self.fp_safe_close()

def cbt_marking_menu_option_box(self, mode, idx):
    #self = main_app
    #if main_app is None: return
    if mode == 'act':
        if self.option_box == 0:
            tmp_target = self.var_slots_jnt[idx]
            core.camera_jnt_focus_default(self, target_jnt=tmp_target, force_focus=True, impact=False)
        elif self.option_box == 1:
            reset_slot(self, idx)
        elif self.option_box == 2:
            clear_slot(self, idx)
    if mode == 'act_rmb':
        tmp_target = self.var_slots_jnt[idx]
        if self.option_box_rmb == 0:
            core.copy_name(tmp_target)
        elif self.option_box_rmb == 1:
            core.copy_attr_to_clipboard(self, tmp_target)
    elif mode == 'index':
        self.option_box = idx
    elif mode == 'index_rmb':
        self.option_box_rmb = idx
    pass

def cbt_mm_close():
    for popup in ('_cbt_popUp_m_LMB_','_cbt_popUp_m_RMB_'):
        if cmds.popupMenu(popup, exists=True):
            cmds.deleteUI(popup)
#endregion
#------------------------------------------#
#region notepad
def notepad_show_cbt(self):
    if self.notepad_cbt:
        try:
            self.notepad_cbt.close()
            #self.notepad_cbt.deleteLater()
        except Exception as error:
            print(f'[CrazyBox #actn-004]: {error}')
        self.notepad_cbt = None
    self._notepad_()

def notepad_calc(self, event, note_pad, type_e):
    if type_e == 'press':
        if event.key() in (QtCore.Qt.Key.Key_Return, QtCore.Qt.Key.Key_Enter):
            cursor = note_pad.textCursor()
            cursor.select(QtGui.QTextCursor.SelectionType.LineUnderCursor)
            line = cursor.selectedText()
            value = core.notepad_calculate(line)
            if value is not None:
                res_str = str(value)
                cursor.insertText(f"{line.strip()} = {value}")

                if event.modifiers() & QtCore.Qt.KeyboardModifier.ControlModifier:
                    end_pos = cursor.position()
                    start_pos = end_pos - len(res_str)

                    cursor.setPosition(start_pos, QtGui.QTextCursor.MoveMode.MoveAnchor)
                    cursor.setPosition(end_pos, QtGui.QTextCursor.MoveMode.KeepAnchor)
                    note_pad.setTextCursor(cursor)
                    event.accept()
                    return

            if event.modifiers() & QtCore.Qt.KeyboardModifier.ControlModifier:
                core.notepad_setAttr(self, note_pad)

        elif event.matches(QtGui.QKeySequence.StandardKey.Paste):
            clipboard = QtWidgets.QApplication.clipboard()
            text = clipboard.text()
            if clipboard.mimeData().hasText() and clipboard.text():
                cursor = note_pad.textCursor()
                need_newline = (
                    not cursor.hasSelection()
                    and not cursor.block().text().strip()
                )
                
                cursor.beginEditBlock()
                cursor.insertText(text.rstrip('\n') if need_newline else text)
                if need_newline:
                    cursor.insertText('\n')
                cursor.endEditBlock()
                
                note_pad.setTextCursor(cursor)
                event.accept()
                return
        
        elif event.key() == QtCore.Qt.Key.Key_Escape:
            note_pad.blockSignals(True)
            cursor = note_pad.textCursor()
            cursor.select(QtGui.QTextCursor.SelectionType.Document)
            cursor.removeSelectedText()
            note_pad.setTextCursor(cursor)
            note_pad.blockSignals(False)
            event.accept()
            return
        QtWidgets.QTextEdit.keyPressEvent(note_pad, event)

    elif type_e == 'release':
        if event.key() == QtCore.Qt.Key.Key_Escape:
            event.accept()
            return
        QtWidgets.QTextEdit.keyReleaseEvent(note_pad, event)

def notepad_double_click(self, event, note_pad):
    QtWidgets.QTextEdit.mouseDoubleClickEvent(note_pad, event)
    core.notepad_setAttr(self, note_pad)

def notepad_contextmenu(self, event, note_pad):
    selected = cmds.ls(selection=True, type='joint', long=True)
    target = selected[0] if selected else (self.var_target_jnt if self.var_target_jnt else '')

    menu = note_pad.createStandardContextMenu()

    if target:
        def paste_to():
            clipboard = QtWidgets.QApplication.clipboard()
            text = clipboard.text()
            if clipboard.mimeData().hasText() and text:
                #cursor = note_pad.textCursor()
                cursor = note_pad.cursorForPosition(event.pos())
                cursor.beginEditBlock()
                if cursor.block().text().strip():
                    cursor.movePosition(QtGui.QTextCursor.MoveOperation.EndOfLine)
                    cursor.insertText('\n')
                #cursor.insertText(f'---> {short_name} <---' + '\n')
                cursor.insertText(text.rstrip('\n') + '\n')
                cursor.endEditBlock()
                note_pad.setTextCursor(cursor)

        def copy_attr():
            core.copy_attr_to_clipboard(self, target)
            paste_to()
        def copy_name():
            core.copy_name(target)
            paste_to()

        short_name = target.split('|')[-1]
        copy_name_target = QtGui.QAction(f'Copy name: {short_name}', menu)
        copy_name_target.triggered.connect(copy_name)

        copy_attr_target = QtGui.QAction(f'Copy attr: {short_name}', menu)
        copy_attr_target.triggered.connect(copy_attr)

        if menu.actions():
            first_action = menu.actions()[0]
            menu.insertAction(first_action, copy_name_target)
            menu.insertAction(first_action, copy_attr_target)
            menu.insertSeparator(first_action)
        else:
            menu.addAction(copy_name_target)
            menu.addAction(copy_attr_target)

    menu.exec(QtGui.QCursor.pos())

    menu.deleteLater()
#region CrazyBox msg
def event_hotkey_msg(self, act_type=None):
    if self.cbt_msg:
        if act_type == 'popup':
            tmp_msg = f'CrazyBox: <html style="color: #FFCA40;">Marking menu</html>'
        elif act_type in ('translate', 'rotate'):
            tmp_jnt = self.var_target_jnt
            jnt_txt = tmp_jnt.split('|')[-1] if tmp_jnt else ''
            trs_txt = f'{act_type}: ' if tmp_jnt else 'CrazyBox'
            tmp_msg = f'{trs_txt}<html style="color: #FFCA40;">{jnt_txt}</html>'
        else:
            tmp_msg = 'CrazyBox'
        cmds.inViewMessage(clear=self.msg_pos)
        cmds.inViewMessage(
            message=tmp_msg, 
            position=self.msg_pos, 
            fade=True,
            fadeInTime = 100,
            fadeStayTime=500,    
        )

#region settings
def toggle_settings_checkbox(self, db_key=None, state=None): 
    if getattr(self, db_key) != state:
        setattr(self, db_key, state)
    current_db_value = state
    self.f_check_db()
    widgets_list = self.checkbox_mode_map[db_key][2:]
    
    for wid in widgets_list:
        if wid is not None:
            if wid.isChecked() != current_db_value:
                wid.blockSignals(True)
                wid.setChecked(current_db_value)
                wid.blockSignals(False)

    if db_key =='local_axis':
        with db.CrazyBox_Undo('local axis'):

            core.local_axis(state, self.var_target_jnt)

    elif db_key =='display_layer':
        with db.CrazyBox_Undo('display layer'):

            core.display_layer(self, state, self.var_target_jnt)

    elif db_key == 'cam_focus':
        core.camera_jnt_focus_default(self, self.var_target_jnt, state, False)

    elif db_key == 'cam_anim':
        if self.wid_cam_speed_lineEdite.isEnabled() != self.cam_anim:
            self.wid_cam_speed_label.setEnabled(self.cam_anim)
            self.wid_cam_speed_lineEdite.setEnabled(self.cam_anim)

    elif db_key in ('popUp_chk', 'focus_chk', 'translate_chk', 'rotate_chk'):
        self.f_tracker_toggle()

    elif db_key == 'rotate_cntx':
        if self.wid_rotate_cntx_t.isEnabled() != self.rotate_cntx:
            self.wid_rotate_cntx_t.setEnabled(self.rotate_cntx)

    elif db_key == 'translate_cntx':
        if self.wid_translate_cntx_t.isEnabled() != self.translate_cntx:
            self.wid_translate_cntx_t.setEnabled(self.translate_cntx)

    elif db_key == 'popUp_cntx':
        if self.wid_popUp_cntx_field.isEnabled() != self.popUp_cntx:
            self.wid_popUp_cntx_field.setEnabled(self.popUp_cntx)

    elif db_key == 'focus_cntx':
        if self.wid_focus_cntx_field.isEnabled() != self.focus_cntx:
            self.wid_focus_cntx_field.setEnabled(self.focus_cntx)

def set_ui_settings(self, db_key, value):
    if db_key in ('cam_fitf', 'cam_offset', 'cam_speed'):
        slider = None
        if db_key != 'cam_speed':
            slider = self.checkbox_mode_map[db_key][2]
        text_edite_list = {
                    'cam_fitf': self.wid_cam_fitF_lineEdite,
                    'cam_offset': self.wid_cam_offset_lineEdite,
                    'cam_speed': self.wid_cam_speed_lineEdite
                    }
        text_edite = text_edite_list[db_key]

        if slider is not None:
            slider.blockSignals(True)
            slider.setValue(int(round(value * 100)))
            slider.blockSignals(False)

        if text_edite is not None:
            if text_edite.text() != f'{value:.2f}':
                text_edite.blockSignals(True)
                text_edite.setText(f'{value:.2f}')
                text_edite.blockSignals(False)

    elif db_key in ('popUp_key', 'popUp_cntx_t', 'focus_key', 'focus_cntx_t',
                    'translate_key', 'translate_cntx_t',
                    'rotate_key', 'rotate_cntx_t'):
        
        text_edit = self.checkbox_mode_map[db_key][2]
        text_edit.setPlaceholderText(value)

        if db_key in ('popUp_key', 'focus_key', 'translate_key', 'rotate_key'):
            key_name = f"{db_key.split('_')[0]}"
            chk_name = f"{key_name}_chk"
            core.hotkey_settings(self, key_name)

            txt_map = {'popUp': 'Mrk. menu','focus': 'Fit View','translate': 'i. Translate','rotate': 'i. Rotate'}
            t_text = f'{txt_map[key_name]} ( {value} )'

            tmp_label = self.checkbox_mode_map[chk_name][3]
            if tmp_label:
                tmp_label.setText(t_text)

    elif db_key in ('translate_RB', 'translate_LB', 'translate_MB',
                    'rotate_RB', 'rotate_LB', 'rotate_MB'):
        tmp_split = db_key.split('_')
        transform = tmp_split[0]
        mouse_key = tmp_split[1]
        implict_label(self, transform, mouse_key, value)
        
    elif db_key in ('sensitivity', 'modifier'):
        if db_key == 'sensitivity':
            wid_key = 'wid_sens'
            tmp_map = {0: 'Translate', 1: 'Rotate', 2: 'Scale'}

        elif db_key == 'modifier':
            wid_key = 'wid_modif'
            tmp_map = {0: 'Shift', 1: 'Ctrl', 2: 'Alt'}

        for idx in range(3):
            key_name = tmp_map[idx]
            float_edite = getattr(self, wid_key, None)[key_name]
            float_edite.setText(f'{value[idx]:.3f}')

                    
def load_ui_settings(self, mode='load'):
    if mode == 'load':
        db.settings(self, 'load')
    else:
        db.settings(self, 'def')

    for db_key in self.checkbox_mode_map:
        value = getattr(self, db_key, None)
        if self.checkbox_mode_map[db_key][1] == 'bool':
            toggle_settings_checkbox(self, db_key, value)
        set_ui_settings(self, db_key, value)