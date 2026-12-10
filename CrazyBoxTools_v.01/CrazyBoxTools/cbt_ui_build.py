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
import time
from PySide6 import QtCore, QtWidgets

import cbt_db as db
import cbt_qt_element as ui_qt
import cbt_action as action

#region cbt_main
def cbt_main(self):
    main_layout = ui_qt.layout_cbt('v', 5, 5, 5, 5, 0, wid_parent=self)

    #--------- main splitter form
    main_splitter = QtWidgets.QSplitter(QtCore.Qt.Vertical) # <---- main
    main_splitter.setContentsMargins(0,0,0,0)
    main_splitter.setSizes([0, 100])
    main_splitter.setCollapsible(1, False)

    #------------------------------------#
    top_spacer_panel = ui_qt.widget_cbt(parent=main_splitter)
    top_spacer_layout = ui_qt.layout_cbt('v', 0, 0, 0, 0, 0, wid_parent=top_spacer_panel)

    #------------------------------------#
    content_panel = ui_qt.widget_cbt(parent=main_splitter)
    content_layout = ui_qt.layout_cbt('v', 0, 0, 0, 0, 0, align='top', wid_parent=content_panel)
    cbt_header(self, content_layout)
    create_body(self, content_layout)
    create_footer(self, content_layout)

    main_layout.addWidget(main_splitter)
    
#region cbt_header
def cbt_header(self, parent=None):
    header_layout = ui_qt.layout_cbt('h', 0, 0, 0, 6,spacing=4)
    icon_size = round((25*self.sf) + 0.01)

    minime = ui_qt.icon_btn(size=icon_size, icon_path=':/nucleus.svg', parent=header_layout)
    minime.clicked.connect(lambda: action.sub_show_cbt(self))

    tmp_wid = ui_qt.widget_cbt(parent=header_layout)
    tmp_layout = ui_qt.layout_cbt('v', wid_parent=tmp_wid)

    tmp_txt_header = 'CrazyBox Tools' if not self.var_target_jnt else self.var_target_jnt.split('|')[-1]

    tmp_btn = ui_qt.button_cbt(tmp_txt_header, None, 30, 'header_btn', tmp_layout)
    tmp_btn.mousePressEvent = lambda event, btn=tmp_btn: action.button_base_press(self, 'header', btn, event)
    tmp_btn.mouseMoveEvent = lambda event, btn=tmp_btn: action.button_base_move(self, 'header', btn, event)
    tmp_btn.mouseReleaseEvent = lambda event, btn=tmp_btn: action.button_base_release(self, 'header', btn, event)
    self.wid_header_btn = tmp_btn
    
    icon_btn = ui_qt.icon_btn(size=icon_size, icon_path=':/sketchPlane.svg', parent=header_layout)
    icon_btn.clicked.connect(lambda: action.notepad_show_cbt(self))
    
    #------ header_group
    header_group = ui_qt.layout_cbt('v', 0, 0, 0, 6, spacing=0)
    header_group.addLayout(header_layout)
    ui_qt.separator_cbt(header_group) #-----------

    parent.addLayout(header_group)
    return header_group

#region create_body
def create_body(self, parent=None):
    self.tabs = QtWidgets.QTabWidget()
    self.tabs.setMinimumHeight(0)

    self.tabs.addTab(slot_manager_widget(self, 8, 10, 8, 5, 'top', spacing_V=8, spacing_H=4), 'Slots Mngr')
    self.tabs.addTab(trs_tab_widget(self, 8, 8, 8, 5, 'top', spacing_V=8, spacing_H=4), 'Manipulate')
    self.tabs.addTab(camera_tab_widget(self, 16, 16, 16, 5, 'top', spacing_V=8, spacing_H=8), 'Camera')
    self.tabs.addTab(settings_tab_widget(self, 8, 16, 8, 8, 'top', spacing_V=8, spacing_H=8), '✱')

    body_layout = ui_qt.layout_cbt('h')
    body_layout.addWidget(self.tabs)
    if parent is not None:
        parent.addLayout(body_layout)
    return body_layout

#region trs_tab_widget
def trs_tab_widget(self, left=0, top=0, right=0, bottom=0, align=None, spacing_V=0, spacing_H=0):
    trs_tab_widget = ui_qt.widget_cbt()
    trs_tab_layout = ui_qt.layout_cbt('v', left, top, right, bottom, spacing=2, align=align, wid_parent=trs_tab_widget)

    # translate
    ui_qt.label_cbt('Translate', 'left', 90, None, 'trs_label', parent=trs_tab_layout)
    trs_base_layout(self, 'translate', spacing_V, spacing_H, checkBox=True, parent=trs_tab_layout)

    # rotate
    rotate_label_layout = ui_qt.layout_cbt('h', spacing=0, parent=trs_tab_layout)
    # ---->

    ui_qt.label_cbt('Rotate', 'left', 50, None, 'trs_label', rotate_label_layout)
    ui_qt.separator_cbt(rotate_label_layout)
    trs_base_layout(self, 'rotate', spacing_V, spacing_H, checkBox=True, parent=trs_tab_layout)

    # scale
    scale_cmd = lambda: f_hide_panel(self)
    self.scale_hide_btn = ui_qt.button_hide('Scale', 20, None, 'slotHide', 'back', 5, 5, parent=trs_tab_layout, connect=scale_cmd)
    # ---->
    scale_xyz_layout = trs_base_layout(self, 'scale', spacing_V, spacing_H, checkBox=False, wid_parent=self.scale_hide_btn)
    ui_qt.separator_cbt(scale_xyz_layout)
    scale_xyz_layout.addSpacing(8)

    # footer
    trs_footer_layout = ui_qt.layout_cbt('h', 0, 0, 0, 0, spacing=4, parent=trs_tab_layout)

    self.wid_trs_hi_check_box = ui_qt.chkBox_cbt('hide -hi', self.flag_hierarchy, None, 30, parent=trs_footer_layout)
    self.wid_trs_hi_check_box.toggled.connect(lambda state: action.hierarchy_toggle(self, state))

    tmp_reset_translate = ui_qt.button_cbt('reset translt', 95, 30, 'reset_trs', parent=trs_footer_layout)
    tmp_reset_translate.clicked.connect(lambda : action.reset_manipul(self, 'translate', 'all'))

    tmp_reset_rotate = ui_qt.button_cbt('reset rotate', 95, 30, 'reset_trs', parent=trs_footer_layout)
    tmp_reset_rotate.clicked.connect(lambda : action.reset_manipul(self, 'rotate', 'all'))

    return trs_tab_widget

def trs_base_layout(self, transform=None, s_V=0, s_H=0, checkBox=True, parent=None, left=0, top=0, right=0, bottom=0, wid_parent=None):
    if transform == 'translate': 
        def_val = 0.0
    elif transform == 'rotate': 
        def_val = 0.0
    else: 
        def_val = 1.0
    trs_base_layout = ui_qt.layout_cbt('v', left=0, top=0, right=0, bottom=0, spacing=s_V, parent=parent, wid_parent=wid_parent)
    mode = transform
    for axis in ('X', 'Y', 'Z'):
        xyz_row_layout = ui_qt.layout_cbt('h', spacing=s_H) 
        # checkBox
        if checkBox:
            tmp_checkbox = ui_qt.chkBox_cbt(f'+/-  {axis}  ' , db.get(self, 'invert', trs=mode, axis=axis), 55, 26, objName='chk_xyz', parent=xyz_row_layout)
            tmp_checkbox.toggled.connect(lambda state, trs=mode, axis=axis: action.invert_data(self, state, trs, axis))
            self.wid_invert_chck[mode][axis] = tmp_checkbox

        # label
        if not checkBox :
            ui_qt.label_cbt(f'{axis}', 'left', width=16, parent=xyz_row_layout)
        tmp_scrubber = ui_qt.button_cbt('<<<  >>>', None, 26, objName='scrubber', parent=xyz_row_layout)
        tmp_scrubber.mousePressEvent = lambda event, axis=axis, trs=mode, sc=tmp_scrubber: action.scrubber_press(self, event, trs, axis, sc)
        tmp_scrubber.mouseMoveEvent = lambda event, axis=axis, trs=mode, sc=tmp_scrubber: action.scrubber_move(self, event, trs, axis, sc)
        tmp_scrubber.mouseReleaseEvent = lambda event, axis=axis, trs=mode, sc=tmp_scrubber: action.scrubber_release(self, event, trs, axis, sc)
        self.wid_scrubber_cbt[mode][axis] = tmp_scrubber
        
        # lineEdit
        if self.var_target_jnt and cmds.objExists(self.var_target_jnt):
            def_val = cmds.getAttr(f'{self.var_target_jnt}.{transform}{axis}')
            
        tmp_lineEdit = ui_qt.float_cbt(def_val, 55, 26, decimal=2, parent=xyz_row_layout)
        tmp_lineEdit.editingFinished.connect(lambda axis=axis, trs=mode: action.field_commit(self, trs, axis))
        self.wid_lineEdit_cbt[mode][axis] = tmp_lineEdit

        trs_base_layout.addLayout(xyz_row_layout)
    return trs_base_layout

#region slot_manager_widget
def slot_manager_widget(self, left=0, top=0, right=0, bottom=0, align=None, spacing_V=0, spacing_H=0):
    slots_tab_widget = ui_qt.widget_cbt()
    slots_tab_layout = ui_qt.layout_cbt('v', left, top, right, bottom, spacing=4, align=align, wid_parent=slots_tab_widget)

    # slots index - 0..4
    slots_base_layout(self, 0, 5, spacing_V, spacing_H, parent=slots_tab_layout)

    slot_cmd = lambda: f_hide_panel(self)
    self.slot_hide_btn = ui_qt.button_hide(None, 20, None, 'slotHide', 'all', 5, 5, parent=slots_tab_layout, connect=slot_cmd)
    
    slots_hide_layout = slots_base_layout(self, 5, 10, spacing_V, spacing_H, wid_parent=self.slot_hide_btn)
    slots_hide_layout.addSpacing(4)
    ui_qt.separator_cbt(slots_hide_layout)
    slots_hide_layout.addSpacing(8)

    # footer
    footer_layout = ui_qt.layout_cbt('h', spacing=4, align='right', parent=slots_tab_layout)


    tmp_txt_hi = 'Hierarchy' if not self.var_root_jnt else self.var_root_jnt.split('|')[-1] 

    button = ui_qt.button_cbt(tmp_txt_hi, 120, 30, 'slot_btn', parent=footer_layout)
    button.mousePressEvent = lambda event, btn=button: action.button_base_press(self, 'hierarchy', btn, event)
    button.mouseReleaseEvent = lambda event, btn=button: action.button_base_release(self, 'hierarchy', btn, event)
    button.mouseMoveEvent = lambda event, btn=button: action.button_base_move(self, 'hierarchy', btn, event)
    button.setProperty('state', 'full')
    self.wid_hierarchy_btn = button
    footer_layout.addStretch()


    resetAll_btn = ui_qt.button_cbt('⭮', 28, 28, 'reset_btn', parent=footer_layout)
    resetAll_btn.clicked.connect(lambda : action.reset_slot(self, 99))

    clearAll_btn = ui_qt.button_cbt('✖', 28, 28, 'clear_btn', parent=footer_layout)
    clearAll_btn.clicked.connect(lambda : action.clear_slot(self, 99))

    return slots_tab_widget

def slots_base_layout(self, start=0, fin=0, s_V=0, s_H=0, parent=None, left=0, top=0, right=0, bottom=0, wid_parent=None):

    slots_base_layout = ui_qt.layout_cbt('v', left=left, top=top, right=right, bottom=bottom, spacing=s_V, parent=parent, wid_parent=wid_parent)

    for idx in range(start, fin):
        row_layout = ui_qt.layout_cbt('h', spacing=s_H, parent=slots_base_layout)

        save_btn = ui_qt.button_cbt('🖬',28, 28, 'save_btn', parent=row_layout)
        save_btn.clicked.connect(lambda val, index=idx: action.save_to_slot(self, index))

        button = ui_qt.button_cbt('', None, 28, 'slot_btn', parent=row_layout)
        button.setProperty('state', 'clear')
        button.mousePressEvent = lambda event, index=idx, btn=button: action.button_base_press(self, 'tab_slot', btn, event, index=index)
        button.mouseReleaseEvent = lambda event, index=idx, btn=button: action.button_base_release(self, 'tab_slot', btn, event)
        button.mouseMoveEvent = lambda event, index=idx, btn=button: action.button_base_move(self, 'tab_slot', btn, event)
        self.wid_tab_slotBtn[idx] = button


        self.wid_tab_resetBtn[idx] = ui_qt.button_cbt('⭮', 28, 28, 'reset_btn', parent=row_layout)
        self.wid_tab_resetBtn[idx].clicked.connect(lambda val, index=idx: action.reset_slot(self, index))
        self.wid_tab_resetBtn[idx].setEnabled(False)

        self.wid_tab_clearBtn[idx] = ui_qt.button_cbt('✖', 28, 28, 'clear_btn', parent=row_layout)
        self.wid_tab_clearBtn[idx].clicked.connect(lambda val, index=idx: action.clear_slot(self, index))
        self.wid_tab_clearBtn[idx].setEnabled(False)
    return slots_base_layout

#region camera_tab_widget
def camera_tab_widget(self, left=0, top=0, right=0, bottom=0, align=None, spacing_V=0, spacing_H=0):
    camera_tab_widget = ui_qt.widget_cbt()

    tab_layout = ui_qt.layout_cbt('v', left, top, right, bottom, spacing=spacing_H, align=align, wid_parent=camera_tab_widget)

    self.wid_camera_focus = ui_qt.chkBox_cbt('Camera focus', self.cam_focus, parent=tab_layout)
    self.wid_camera_focus.toggled.connect(lambda state: action.toggle_settings_checkbox(self, 'cam_focus', state))
    ui_qt.separator_cbt(tab_layout)

    self.wid_camera_hi_f = ui_qt.chkBox_cbt('Hierarchy focus', self.cam_hi, parent=tab_layout)
    self.wid_camera_hi_f.toggled.connect(lambda state: action.toggle_settings_checkbox(self, 'cam_hi', state))

    self.wid_camera_slide_f = ui_qt.chkBox_cbt('Sliding camera', self.cam_slide, parent=tab_layout)
    self.wid_camera_slide_f.toggled.connect(lambda state: action.toggle_settings_checkbox(self, 'cam_slide', state))

    tmp_layout = ui_qt.layout_cbt('h', spacing=2, parent=tab_layout)
    self.wid_camera_anim = ui_qt.chkBox_cbt('Animation camera', self.cam_anim, parent=tmp_layout)
    self.wid_camera_anim.toggled.connect(lambda state: action.toggle_settings_checkbox(self, 'cam_anim', state))
    self.wid_cam_speed_label = ui_qt.label_cbt('time', 'right', parent=tmp_layout, enable=self.cam_anim)
    
    tmp_float = ui_qt.float_cbt(self.cam_speed, 50, 25, 2, parent=tmp_layout)
    tmp_float.editingFinished.connect(lambda: action.cam_settings_slider(self, mode='speed', act='edite'))
    tmp_float.setEnabled(self.cam_anim)
    self.wid_cam_speed_lineEdite = tmp_float


    # --- Camera fit factor
    tmp_cam_layout = ui_qt.layout_cbt('h', spacing=spacing_V, align='center', parent=tab_layout)
        # label
    ui_qt.label_cbt('Fit factor', None, 50, None, parent=tmp_cam_layout)
        # lineEdite
    self.wid_cam_fitF_lineEdite = ui_qt.float_cbt(self.cam_fitf, 50, 25, 2, parent=tmp_cam_layout)
    self.wid_cam_fitF_lineEdite.editingFinished.connect(lambda: action.cam_settings_slider(self, mode='ff', act='edite'))
        # slider
    self.wid_camera_fit = ui_qt.slider_cbt(self.cam_fitf, 0.1, 1, None, None, parent=tmp_cam_layout)
    self.wid_camera_fit.sliderPressed.connect(lambda: action.cam_settings_slider(self, mode='ff', act='press'))
    self.wid_camera_fit.sliderMoved.connect(lambda value: action.cam_settings_slider(self, val=value, mode='ff', act='drag'))
    self.wid_camera_fit.sliderReleased.connect(lambda: action.cam_settings_slider(self, mode='ff', act='release'))

    # --- Camera offse
    tmp_cam_layout = ui_qt.layout_cbt('h', spacing=spacing_V, align='center', parent=tab_layout)
        # label
    ui_qt.label_cbt('Offset', None, 50, None, parent=tmp_cam_layout)

        # lineEdite
    self.wid_cam_offset_lineEdite = ui_qt.float_cbt(self.cam_offset, 50, 25, 2, parent=tmp_cam_layout)
    self.wid_cam_offset_lineEdite.editingFinished.connect(lambda: action.cam_settings_slider(self, mode='offset', act='edite'))

        # slider
    self.wid_camera_offset = ui_qt.slider_cbt(self.cam_offset, 2.5, 30, None, None, parent=tmp_cam_layout)
    self.wid_camera_offset.sliderPressed.connect(lambda: action.cam_settings_slider(self, mode='offset', act='press'))
    self.wid_camera_offset.sliderMoved.connect(lambda value: action.cam_settings_slider(self, val=value, mode='offset', act='drag'))
    self.wid_camera_offset.sliderReleased.connect(lambda: action.cam_settings_slider(self, mode='offset', act='release'))

    tmp_layout = ui_qt.layout_cbt('h', parent=tab_layout)

    tmp_layout.addStretch()
    tmp_btn = ui_qt.button_cbt('test', 90, 25, parent=tmp_layout)
    tmp_btn.clicked.connect(lambda val: action.camera_test(self))
    
    return camera_tab_widget

#region settings_tab_widget
def settings_tab_widget(self, left=0, top=0, right=0, bottom=0, align=None, spacing_V=0, spacing_H=0):
    settings_tab_widget = ui_qt.widget_cbt()
    tab_layout = ui_qt.layout_cbt('v', left, top, right, bottom, spacing=spacing_H, align=align, wid_parent=settings_tab_widget)

    scroll_area = QtWidgets.QScrollArea()
    scroll_area.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
    scroll_area.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
    scroll_area.setWidgetResizable(True)
    scroll_area.setFrameShape(QtWidgets.QFrame.NoFrame)
    tab_layout.addWidget(scroll_area)

    scroll_content = ui_qt.widget_cbt()
    scroll_area.setWidget(scroll_content)

    scroll_layout = ui_qt.layout_cbt('v', left= 8, top=0, right= 8, bottom=5, spacing=8, wid_parent=scroll_content)

#display
    tmp_wid = ui_qt.button_hide('display', 20, None, 'hide', separator='back', spacing_label=5, spacing_v=5, parent=scroll_layout)
    tmp_other_layout = ui_qt.layout_cbt('v', spacing=8, wid_parent=tmp_wid)

    #region display
    tmp_chk = ui_qt.chkBox_cbt('Display layer', self.display_layer, parent=tmp_other_layout)
    tmp_chk.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'display_layer', checked))
    self.wid_layer_check_box = tmp_chk

    tmp_chk = ui_qt.chkBox_cbt('Local axis', self.local_axis, parent=tmp_other_layout)
    tmp_chk.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'local_axis', checked))
    self.wid_axis_check_box = tmp_chk

    ui_qt.separator_cbt(parent=tmp_other_layout)
    tmp_chk = ui_qt.chkBox_cbt('CrazyBox gizmo', self.cbt_gizmo, parent=tmp_other_layout)
    tmp_chk.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'cbt_gizmo', checked))
    self.wid_gizmo_check_box = tmp_chk


    msg_pos_layuout = ui_qt.layout_cbt('h', spacing=30, parent=tmp_other_layout)
    tmp_chk = ui_qt.chkBox_cbt('CrazyBox msg', self.cbt_msg, parent=msg_pos_layuout)
    tmp_chk.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'cbt_msg', checked))
    self.wid_msg_check_box = tmp_chk

    tmp_bitton = ui_qt.button_cbt(self.msg_pos, 120, 25,parent=msg_pos_layuout)
    tmp_bitton.clicked.connect(lambda: action.msg_postion_menu(self, tmp_bitton))
    self.wid_msg_pos = tmp_bitton

    
    ui_qt.separator_cbt(parent=tmp_other_layout)
    tmp_chk = ui_qt.chkBox_cbt('debug border', self.debug_border, parent=tmp_other_layout)
    tmp_chk.toggled.connect(lambda checked: setattr(self, 'debug_border', checked))

#slot settings
    tmp_wid = ui_qt.button_hide('slot settings', 20, None, 'hide', separator='back', spacing_label=5, spacing_v=5, parent=scroll_layout)
    tmp_slot_layout = ui_qt.layout_cbt('v', spacing=8, wid_parent=tmp_wid)

    #region slot checkBox

    tmp_chk = ui_qt.chkBox_cbt('Enable slot right-click menu', self.slot_menu, parent=tmp_slot_layout)
    tmp_chk.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'slot_menu', checked))
    self.wid_slot_menu_check_box = tmp_chk

    tmp_chk = ui_qt.chkBox_cbt('Reset transforms on slot clear', self.clear_reset, parent=tmp_slot_layout)
    tmp_chk.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'clear_reset', checked))
    self.wid_cl_reset_check_box = tmp_chk

    tmp_chk = ui_qt.chkBox_cbt('Move existing joint to new slot', self.new_re_save, parent=tmp_slot_layout)
    tmp_chk.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'new_re_save', checked))
    self.wid_new_save_check_box = tmp_chk

    tmp_chk = ui_qt.chkBox_cbt('Allow overwriting joint attributes', self.re_save, parent=tmp_slot_layout)
    tmp_chk.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 're_save', checked))
    self.wid_re_save_check_box = tmp_chk

    #endregion

#clipboard
    tmp_wid = ui_qt.button_hide('clipboard settings', 20, None, 'hide', separator='back', spacing_label=5, spacing_v=5, parent=scroll_layout)
    tmp_copy_layout = ui_qt.layout_cbt('v', spacing=8, wid_parent=tmp_wid)

    #region clipboard checkBox
    tmp_chk = ui_qt.chkBox_cbt('Auto-copy joint name on slot right-click', self.copy_past, parent=tmp_copy_layout)
    tmp_chk.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'copy_past', checked))
    self.wid_copy_past_check_box = tmp_chk

    tmp_chk = ui_qt.chkBox_cbt('Auto-copy joint name on slot select', self.copy_past_act, parent=tmp_copy_layout)
    tmp_chk.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'copy_past_act', checked))
    self.wid_copy_act_check_box = tmp_chk

    tmp_chk = ui_qt.chkBox_cbt('Auto-copy transform changes', self.copy_attr, parent=tmp_copy_layout)
    tmp_chk.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'copy_attr', checked))
    self.wid_copy_attr_check_box = tmp_chk

    ui_qt.separator_cbt(tmp_copy_layout)

    tmp_chk = ui_qt.chkBox_cbt('Include scale', self.copy_scale, parent=tmp_copy_layout)
    tmp_chk.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'copy_scale', checked))
    self.wid_copy_scale_check_box = tmp_chk
    #endregion

#paint mode
    tmp_wid = ui_qt.button_hide('paint mode', 20, None, 'hide', separator='back', spacing_label=5, spacing_v=5, parent=scroll_layout)
    tmp_paint_layout = ui_qt.layout_cbt('v', spacing=8, wid_parent=tmp_wid)

    #region paint mode checkBox
    tmp_chk = ui_qt.chkBox_cbt('Select influence on slot right-click', self.art_select, parent=tmp_paint_layout)
    tmp_chk.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'art_select', checked))
    self.wid_sl_art_check_box = tmp_chk

    tmp_chk = ui_qt.chkBox_cbt('Save active influence to slot', self.art_save, parent=tmp_paint_layout)
    tmp_chk.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'art_save', checked))
    self.wid_art_save_check_box = tmp_chk
    #endregion

#sensitivity
    tmp_wid = ui_qt.button_hide('sensitivity', 20, None, 'hide', separator='back', spacing_label=5, spacing_v=5, parent=scroll_layout)
    tmp_sens_layout = ui_qt.layout_cbt('v', spacing=8, align='left', wid_parent=tmp_wid)

    #region sensitivity checkBox

    tmp_base_sens = ui_qt.layout_cbt('v', spacing=5, parent=tmp_sens_layout)
    ui_qt.label_cbt('Base sensitivity', objName='mid_bold_label', parent=tmp_base_sens)

    tmp_h_layout = ui_qt.layout_cbt('h', spacing=10, parent=tmp_base_sens)
    tmp_index = 0
    for tmp_name in ('Translate', 'Rotate', 'Scale'):
        tmp_v_layout = ui_qt.layout_cbt('v', parent=tmp_h_layout)
        ui_qt.label_cbt(tmp_name, 'center', 55, parent=tmp_v_layout)

        self.wid_sens[tmp_name] = ui_qt.float_cbt(self.sensitivity[tmp_index], 55, 25, parent=tmp_v_layout)
        self.wid_sens[tmp_name].editingFinished.connect(lambda s_type='sensitivity', s_name=tmp_name, index=tmp_index: 
                                                        action.sens_settings_edit(self, s_type, s_name, index))
        tmp_index += 1 
    tmp_base_modif = ui_qt.layout_cbt('v', spacing=5, parent=tmp_sens_layout)
    ui_qt.label_cbt('Modifiers', objName='mid_bold_label', parent=tmp_base_modif)
    
    tmp_h_layout = ui_qt.layout_cbt('h', spacing=10, parent=tmp_base_modif)
    tmp_index = 0
    for tmp_name in ('Shift', 'Ctrl', 'Alt'):
        tmp_v_layout = ui_qt.layout_cbt('v', parent=tmp_h_layout)
        ui_qt.label_cbt(tmp_name, 'center', 55, parent=tmp_v_layout)

        self.wid_modif[tmp_name] = ui_qt.float_cbt(self.modifier[tmp_index], 55, 25, parent=tmp_v_layout)
        self.wid_modif[tmp_name].editingFinished.connect(lambda s_type='modifier', s_name=tmp_name, index=tmp_index: 
                                                         action.sens_settings_edit(self, s_type, s_name, index))
        tmp_index += 1 
    #endregion

#hotkeys
    tmp_wid = ui_qt.button_hide('hotkeys', 20, None, 'hide', separator='back', spacing_label=5, spacing_v=5, parent=scroll_layout)
    tmp_hotkey_layout = ui_qt.layout_cbt('v', spacing=8, align='left', wid_parent=tmp_wid)

    #region hotkey

        #region hotkey popUp
    tmp_h_layout = ui_qt.layout_cbt('h', spacing=3, align='left', parent=tmp_hotkey_layout)
    self.wid_popUp_check_box = ui_qt.chkBox_cbt('Marking menu', self.popUp_chk, 100, parent=tmp_h_layout)
    self.wid_popUp_check_box.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'popUp_chk', checked))

    tmp_h_layout.addStretch()

    ui_qt.label_cbt('hotkey :', width=45, parent=tmp_h_layout)
    self.wid_key_popUp_field = ui_qt.text_cbt(self.popUp_key, 20, 20, objName='hotkey', assign_key=True, symbl=True, placeholder=True, parent=tmp_h_layout)
    self.wid_key_popUp_field.editingFinished.connect(lambda key_name='popUp': action.text_key(self, key_name))

    #--------------------
    self.wid_popUp_cntx = ui_qt.widget_cbt(parent=tmp_hotkey_layout)
    tmp_layout = ui_qt.layout_cbt('h', spacing=5, align='left', wid_parent=self.wid_popUp_cntx)

    self.wid_popUp_cntx_check_box = ui_qt.chkBox_cbt('respect context:', self.popUp_cntx, width=105, parent=tmp_layout)
    self.wid_popUp_cntx_check_box.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'popUp_cntx', checked))
    
    self.wid_popUp_cntx_field = ui_qt.text_cbt(self.popUp_cntx_t, height=25, objName='hotkey', align='left', placeholder=True, parent=tmp_layout)
    self.wid_popUp_cntx_field.editingFinished.connect(lambda key_name='popUp_cntx_t': action.text_field(self, key_name))
    self.wid_popUp_cntx_field.setEnabled(self.popUp_cntx)

    ui_qt.separator_cbt(tmp_hotkey_layout)

        #endregion
    
        #region focus menu
    tmp_h_layout = ui_qt.layout_cbt('h', spacing=3, align='left', parent=tmp_hotkey_layout)
    self.wid_focus_check_box = ui_qt.chkBox_cbt('Fit view', self.focus_chk, 100, parent=tmp_h_layout)
    self.wid_focus_check_box.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'focus_chk', checked))

    tmp_h_layout.addStretch()

    ui_qt.label_cbt('hotkey :', width=45, parent=tmp_h_layout)
    self.wid_focus_key_field = ui_qt.text_cbt(
        self.focus_key, 20, 20, objName='hotkey', assign_key=True, symbl=True, placeholder=True, parent=tmp_h_layout)
    self.wid_focus_key_field.editingFinished.connect(lambda key_name='focus': action.text_key(self, key_name))

    tmp_h_layout = ui_qt.layout_cbt('h', spacing=3, align='left', parent=tmp_hotkey_layout)
    
    self.wid_focus_jnt_check_box = ui_qt.chkBox_cbt('selected first', self.focus_jnt_first, width=110, parent=tmp_h_layout)
    self.wid_focus_jnt_check_box.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'focus_jnt_first', checked))

    tmp_h_layout.addStretch()

    ui_qt.label_cbt('alt FitView', align='right', parent=tmp_h_layout)
    self.wid_focus_alt_check_box = ui_qt.chkBox_cbt(None, self.focus_alt, 16, parent=tmp_h_layout)
    self.wid_focus_alt_check_box.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'focus_alt', checked))

    #--------------------
    self.wid_focus_cntx = ui_qt.widget_cbt(parent=tmp_hotkey_layout)
    tmp_layout = ui_qt.layout_cbt('h', spacing=5, align='left', wid_parent=self.wid_focus_cntx)

    self.wid_focus_cntx_check_box = ui_qt.chkBox_cbt('respect context:', self.focus_cntx, width=105, parent=tmp_layout)
    self.wid_focus_cntx_check_box.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'focus_cntx', checked))
    
    self.wid_focus_cntx_field = ui_qt.text_cbt(self.focus_cntx_t, height=25, objName='hotkey', align='left', placeholder=True, parent=tmp_layout)
    self.wid_focus_cntx_field.editingFinished.connect(lambda key_name='focus_cntx_t': action.text_field(self, key_name))
    self.wid_focus_cntx_field.setEnabled(self.focus_cntx)
    ui_qt.separator_cbt(tmp_hotkey_layout)
        #endregion

        #region Implicit transform

    for transform in ('translate', 'rotate'):
        tmp_v_layout = ui_qt.layout_cbt('v', spacing=10, parent=tmp_hotkey_layout)
        tmp_h_layout = ui_qt.layout_cbt('h', spacing=3, align='left', parent=tmp_v_layout)

        transform_check = ui_qt.chkBox_cbt(f'Implicit {transform} :', getattr(self, f'{transform}_chk'), 115, parent=tmp_h_layout)
        transform_check.toggled.connect(lambda checked, tmp_chek=f'{transform}_chk': action.toggle_settings_checkbox(self, tmp_chek, checked))
        setattr(self, f'wid_{transform}_check_box', transform_check)
        tmp_h_layout.addStretch()
        ui_qt.label_cbt('hotkey :', width=45, parent=tmp_h_layout)
        tmp_key_transform = ui_qt.text_cbt(
            getattr(self, f'{transform}_key'), 20, 20, objName='hotkey', assign_key=True, symbl=True, placeholder=True, parent=tmp_h_layout)
        tmp_key_transform.editingFinished.connect(lambda key_name=transform: action.text_key(self, key_name))
        setattr(self, f'wid_{transform}_key_field', tmp_key_transform)

        tmp_wid = ui_qt.widget_cbt(parent=tmp_v_layout)
        tmp_wid.setMaximumWidth(255)
        tmp_transform_v_layout = ui_qt.layout_cbt('v', spacing=8, wid_parent=tmp_wid)

        tmp_nameMap = {'LB': 'LMB ↔', 'MB': 'MMB ↔', 'RB': 'RMB ↔',}
        tmp_transform_layout = ui_qt.layout_cbt('h', spacing=2, parent=tmp_transform_v_layout)
        for mouse_key in tmp_nameMap:
            tmp_value = getattr(self, f'{transform}_{mouse_key}')
            tmp_name = tmp_nameMap[mouse_key]

            tmp_l = ui_qt.layout_cbt('h', align='left', parent=tmp_transform_layout)

            ui_qt.label_cbt(tmp_name, objName='mouse_btn_label', parent=tmp_l)

            tmp_btn = ui_qt.button_cbt(tmp_value, 25, 25, parent=tmp_l)
            tmp_btn.clicked.connect(lambda val, button=tmp_btn, m_key=mouse_key, k_key=transform : action.menu_xyz(self, button, m_key, k_key, 'main'))
            self.wid_implicit_btn[transform][mouse_key] = tmp_btn

        #--------------------
        tmp_transform_layout = ui_qt.layout_cbt('h', spacing=3, align='left', parent = tmp_transform_v_layout)

        tmp_cntx = ui_qt.chkBox_cbt('respect context:', getattr(self, f'{transform}_cntx'), width=105, parent=tmp_transform_layout)
        tmp_cntx.toggled.connect(lambda checked, key_name=f'{transform}_cntx' : action.toggle_settings_checkbox(self, key_name, checked))
        setattr(self, f'wid_{transform}_cntx', tmp_cntx)
        
        tmp_cntx_t = ui_qt.text_cbt(getattr(self, f'{transform}_cntx_t'), height=25, objName='hotkey', align='left', placeholder=True, parent=tmp_transform_layout)
        tmp_cntx_t.editingFinished.connect(lambda key_name=f'{transform}_cntx_t': action.text_field(self, key_name))
        tmp_cntx_t.setEnabled(getattr(self, f'{transform}_cntx'))
        setattr(self, f'wid_{transform}_cntx_t', tmp_cntx_t)
        if transform != 'rotate':
            ui_qt.separator_cbt(tmp_v_layout)
        #endregion

    #endregion

#------------- end scrol bar ---------#

    scroll_layout.addStretch()
    ui_qt.separator_cbt(parent=tab_layout)

#region load/save button
    temp_layout = ui_qt.layout_cbt('h', align='right', parent=tab_layout)
    save_settings_btn = ui_qt.button_cbt('Save', 70, 25, parent=temp_layout)
    save_settings_btn.clicked.connect(lambda: db.settings(self, 'save'))

    load_settings_btn = ui_qt.button_cbt('Load', 70, 25, parent=temp_layout)
    load_settings_btn.clicked.connect(lambda: action.load_ui_settings(self, 'load'))

    default_settings_btn = ui_qt.button_cbt('Default', 70, 25, parent=temp_layout)
    default_settings_btn.clicked.connect(lambda: action.load_ui_settings(self, 'def'))
    #endregion

    temp_layout.addStretch(0)
    tmp_label = ui_qt.button_cbt(f'{self.main_version}',width=25, objName='hide', parent=temp_layout)
    tmp_label.clicked.connect(lambda : 
                              cmds.confirmDialog(
                                  title=f'CrazyBox {self.main_version}', 
                                  message=self.txt_settings_msg, 
                                  button=["OK"], 
                                  defaultButton="OK", 
                                  p = f'{str(self.parentWidget().objectName())}'))

    return settings_tab_widget

#region create_footer
def create_footer(self, parent=None):
    footer_layout = QtWidgets.QHBoxLayout()

    if parent is not None:
        parent.addLayout(footer_layout)
    return footer_layout

def f_hide_panel(self):
    #print(f'old self.tabs.height(): {self.tabs.height()}')
    #print(f'old self.scale_hide_btn.height(): {self.scale_hide_btn.height()}')
    #print(f'old self.slot_hide_btn.height(): {self.slot_hide_btn.height()}')
    scale_flag = not self.scale_hide_btn.isHidden()
    slot_flag = not self.slot_hide_btn.isHidden()
    target_height = 471*self.sf if slot_flag else (443*self.sf if scale_flag else 325*self.sf)

    self.tabs.setMinimumHeight(target_height)

#----------# mini me #----------#
#region sub_header
def sub_header(self):
    def move(event):
        if not self.can_move: return
        if event.buttons() == QtCore.Qt.MouseButton.LeftButton:
            current_time = time.perf_counter()
            if current_time - self.last_ui_time < 0.008:
                return
            self.last_ui_time = current_time

            tmp_global_pos = event.globalPosition().toPoint()
            tmp_delta = tmp_global_pos - self.mouse_global_pos
            new_value = self.tmp_value + tmp_delta

            self.sub_cbt_win.move(new_value)

    def press(event):
        event_button = event.button()
        if event_button == QtCore.Qt.MouseButton.LeftButton:
            action.sub_header(self, mode='press', wid=self.sub_header_label)

            self.tmp_value = self.sub_cbt_win.pos()
            self.mouse_global_pos = event.globalPosition().toPoint()

            self.can_move = True
            if sub_btn_close.underMouse() or sub_check_box.underMouse():
                self.can_move = False
                return
        elif event_button == QtCore.Qt.MouseButton.RightButton:
            action.reset_slot(self, self.var_target_index)
            action.sub_header(self, mode='press', wid=self.sub_header_label)

    def release(event):
        event_button = event.button()
        if event_button == QtCore.Qt.MouseButton.LeftButton:
            action.sub_header(self, mode='release', wid=self.sub_header_label)

            self.sub_pos = (self.sub_cbt_win.pos().x(), self.sub_cbt_win.pos().y())

        elif event_button == QtCore.Qt.MouseButton.RightButton:
            action.sub_header(self, mode='release', wid=self.sub_header_label)
        self.can_move = False

    def hover(event):
        event_type = event.type()
        self.can_move = False
        if event_type == QtCore.QEvent.Type.Enter:
            self.sub_pos = (self.sub_cbt_win.pos().x(), self.sub_cbt_win.pos().y())
            action.sub_header(self, mode='enter', wid=self.sub_header_label)
        elif event_type == QtCore.QEvent.Type.Leave:
            action.sub_header(self, mode='leave', wid=self.sub_header_label)

    sub_header_widget = ui_qt.widget_cbt()
    sub_header_widget.mousePressEvent = press
    sub_header_widget.mouseReleaseEvent = release
    sub_header_widget.mouseMoveEvent = move
    sub_header_widget.enterEvent = hover
    sub_header_widget.leaveEvent = hover

    sub_heder = ui_qt.layout_cbt('h', 8, 8, 8, 6, 5, wid_parent=sub_header_widget)

    sub_check_box = ui_qt.chkBox_cbt('', self.sub_opacity, 18, 18, parent=sub_heder)
    sub_check_box.toggled.connect(lambda checked: setattr(self, 'sub_opacity', checked))

    tmp_text = self.var_target_jnt.split('|')[-1] if self.var_target_jnt else 'CrazyBox: mini me'
    self.sub_header_label = ui_qt.label_cbt(tmp_text, 'center', objName='Header', parent=sub_heder)

    sub_btn_close = ui_qt.button_cbt('✖', width=25, height=25, objName='clear_btn', parent=sub_heder)
    sub_btn_close.clicked.connect(self.sub_safe_close)
    return sub_header_widget

def sub_tab(self):
    tab_widget = QtWidgets.QTabWidget()
    tab_widget.addTab(sub_tab_transform(self, 'translate'), 'Trans')
    tab_widget.addTab(sub_tab_transform(self, 'rotate'), 'Rot')
    tab_widget.addTab(sub_tab_transform(self, 'scale'), 'Scale')
    tab_widget.addTab(sub_cam_settings(self), 'Cam')
    tab_widget.addTab(sub_settings(self), '✱')
    tab_widget.setCurrentIndex(self.sub_tab_index)
    tab_widget.currentChanged.connect(lambda index: setattr(self, 'sub_tab_index', index))
    return tab_widget

def sub_tab_transform(self, trs=None):
    def_val = '>>>>>'

    tmp_wid = ui_qt.widget_cbt(8, 10, 8, 6)
    tmp_layout_v = ui_qt.layout_cbt('v', spacing=5, align='top', wid_parent=tmp_wid)

    for axis in ('X', 'Y','Z'):
        tmp_layout_h = ui_qt.layout_cbt('h', spacing=5, parent=tmp_layout_v)

        # checkBox
        if trs != 'scale':
            tmp_checkbox = ui_qt.chkBox_cbt(f'+/-  {axis}  ' , db.get(self, 'invert', trs=trs, axis=axis), 55, 25, objName='chk_xyz', parent=tmp_layout_h)
            tmp_checkbox.toggled.connect(lambda state, trs=trs, axis=axis: action.invert_data(self, state, trs, axis))
            self.wid_invert_sub_chck[trs][axis] = tmp_checkbox
        # label
        if trs == 'scale' :
            ui_qt.label_cbt(f'{axis}', 'left', width=16, objName='mid_bold_label', parent=tmp_layout_h)
        # scrubber
        if self.var_target_jnt and cmds.objExists(self.var_target_jnt):
            tmp_value = cmds.getAttr(f'{self.var_target_jnt}.{trs}{axis}')
            def_val = f'<<  {tmp_value:.3f}  >>'

        tmp_scrubber = ui_qt.button_cbt(def_val, None, 26, objName='scrubber', parent=tmp_layout_h)
        tmp_scrubber.mousePressEvent = lambda event, axis=axis, trs=trs, sc=tmp_scrubber: action.scrubber_press(self, event, trs, axis, sc)
        tmp_scrubber.mouseMoveEvent = lambda event, axis=axis, trs=trs, sc=tmp_scrubber: action.scrubber_move(self, event, trs, axis, sc)
        tmp_scrubber.mouseReleaseEvent = lambda event, axis=axis, trs=trs, sc=tmp_scrubber: action.scrubber_release(self, event, trs, axis, sc)
        self.wid_scrubber_sub_cbt[trs][axis] = tmp_scrubber

    return tmp_wid

def sub_settings(self):
    tmp_wid = ui_qt.widget_cbt(8, 10, 8, 6)
    tmp_layout_h = ui_qt.layout_cbt('h', align='top', wid_parent=tmp_wid)

    tmp_layout_v = ui_qt.layout_cbt('v', align='top' ,parent=tmp_layout_h)

    tmp_text = f'Mrk. menu ( {self.popUp_key} )'
    tmp_chk = ui_qt.chkBox_cbt(tmp_text, self.popUp_chk, parent=tmp_layout_v)
    tmp_chk.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'popUp_chk', checked))
    self.checkbox_mode_map['popUp_chk'][3] = tmp_chk

    tmp_text = f'Fit View ( {self.focus_key} )'
    tmp_chk = ui_qt.chkBox_cbt(tmp_text, self.focus_chk, parent=tmp_layout_v)
    tmp_chk.toggled.connect(lambda checked: action.toggle_settings_checkbox(self, 'focus_chk', checked))
    self.checkbox_mode_map['focus_chk'][3] = tmp_chk

    for transform, tmp_text in {'translate': 'Translate', 'rotate': 'Rotate'}.items():
        t_text = f'i. {tmp_text} ( {getattr(self, f'{transform}_key')} )'
        tmp_sub_chk = ui_qt.chkBox_cbt(t_text, getattr(self, f'{transform}_chk'), parent=tmp_layout_v)
        tmp_sub_chk.toggled.connect(lambda checked, tmp_chek=f'{transform}_chk': action.toggle_settings_checkbox(self, tmp_chek, checked))
        setattr(self, f'wid_sub_{transform}_check_box', tmp_sub_chk)
        self.checkbox_mode_map[f'{transform}_chk'][3] = tmp_sub_chk
    
    tmp_layout_v = ui_qt.layout_cbt('v', spacing=5, parent=tmp_layout_h)
    for transform, tmp_text in {'translate': 'Translate', 'rotate': 'Rotate'}.items():
        ui_qt.label_cbt(tmp_text, align='center', objName='mid_bold_label', parent=tmp_layout_v)
        tmp_layout_h_xyz = ui_qt.layout_cbt('h', spacing=8, parent=tmp_layout_v)
        for tmp_key in ('LB','MB', 'RB'):
            tmp_vale = getattr(self, f'{transform}_{tmp_key}')
            tmp_text = f'{tmp_key}: {tmp_vale}'
            
            tmp_label = ui_qt.button_cbt(tmp_text, width= 33, height=18, objName='hide', parent=tmp_layout_h_xyz)
            tmp_label.setProperty('align', 'center')

            tmp_label.clicked.connect(lambda val, button=tmp_label, m_key=tmp_key, k_key=transform : action.menu_xyz(self, button, m_key, k_key))
            self.wid_imp_label[transform][tmp_key] = tmp_label
    return tmp_wid

def sub_cam_settings(self):
    tmp_wid_main = ui_qt.widget_cbt(8, 10, 8, 6)
    tmp_layout_v = ui_qt.layout_cbt('v', align='top', wid_parent=tmp_wid_main)

    tmp_wid = ui_qt.chkBox_cbt('Camera focus', self.cam_focus, parent=tmp_layout_v)
    tmp_wid.toggled.connect(lambda state: action.toggle_settings_checkbox(self, 'cam_focus', state))
    self.checkbox_mode_map['cam_focus'][4] = tmp_wid

    tmp_wid = ui_qt.chkBox_cbt('Hierarchy focus', self.cam_hi, parent=tmp_layout_v)
    tmp_wid.toggled.connect(lambda state: action.toggle_settings_checkbox(self, 'cam_hi', state))
    self.checkbox_mode_map['cam_hi'][3] = tmp_wid

    tmp_wid = ui_qt.chkBox_cbt('Sliding camera', self.cam_slide, parent=tmp_layout_v)
    tmp_wid.toggled.connect(lambda state: action.toggle_settings_checkbox(self, 'cam_slide', state))
    self.checkbox_mode_map['cam_slide'][3] = tmp_wid

    tmp_wid = ui_qt.chkBox_cbt('Animation camera', self.cam_anim, parent=tmp_layout_v)
    tmp_wid.toggled.connect(lambda state: action.toggle_settings_checkbox(self, 'cam_anim', state))
    self.checkbox_mode_map['cam_anim'][3] = tmp_wid

    return tmp_wid_main

#----------# notepad #----------#
#region notepad
def notepad_header (self):
    def press(event):
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            self.tmp_value = self.notepad_cbt.pos()
            self.mouse_global_pos = event.globalPosition().toPoint()
            if btn_note_close.underMouse() or opacity_note_chck.underMouse():
                self.can_move = False
                return
            self.can_move = True
    def release(event):
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            self.notepad_pos = (self.notepad_cbt.pos().x(), self.notepad_cbt.pos().y())
            self.can_move = False
    def move(event):
        if not self.can_move: return
        if event.buttons() == QtCore.Qt.MouseButton.LeftButton:
            current_time = time.perf_counter()
            if current_time - self.last_ui_time < 0.008:
                return
            self.last_ui_time = current_time

            tmp_global_pos = event.globalPosition().toPoint()
            tmp_delta = tmp_global_pos - self.mouse_global_pos
            new_value = self.tmp_value + tmp_delta
            
            self.notepad_cbt.move(new_value)
    def hover(event):
        self.can_move = False
    def notepad_safe_close():
        if self.notepad_cbt:
            self.notepad_cbt.close()
        
    header_widget = ui_qt.widget_cbt()
    header_widget.setFixedHeight(40*self.sf)
    header_widget.mousePressEvent = press
    header_widget.mouseReleaseEvent = release
    header_widget.mouseMoveEvent = move
    header_widget.enterEvent = hover
    header_widget.leaveEvent = hover

    header_layout = ui_qt.layout_cbt('h', 8, 8, 8, 6, 5, wid_parent=header_widget)

    opacity_note_chck = ui_qt.chkBox_cbt('', self.notepad_opacity, 18, 18, parent=header_layout)
    opacity_note_chck.toggled.connect(lambda checked: setattr(self, 'notepad_opacity', checked))

    ui_qt.label_cbt('CrazyBox: notepad', 'center', objName='Header', parent=header_layout)

    btn_note_close = ui_qt.button_cbt('✖', width=24, height=24, objName='clear_btn', parent=header_layout)
    btn_note_close.clicked.connect(notepad_safe_close)
    return header_widget

#----------# marking menu #----------#
#region marking_menu
def marking_menu_LMB(self, mm_parent):
    import cbt_core as core
    cmds.popupMenu(
        '_cbt_popUp_m_LMB_', markingMenu=True, button=1,
        allowOptionBoxes=True, 
        parent = mm_parent,
        pmc = lambda *val: action.cbt_mm_check(self, *val),
        alt = False, ctl=False, sh=False
        )
    option_flag= {0:False, 1: False, 2: False}
    option_icon = {0:'Exposure.png', 1: 'CN_refresh.png', 2: 'delete.png'}
    option_flag[self.option_box] = True

    SlotMap = ('W', 'NW', 'N', 'NE', 'E', 'SE', 'S', 'SW')

    db_jnt_target = self.var_target_jnt

    for idx in range(8):
        tmp_jnt = self.var_slots_jnt[idx]
        
        if SlotMap[idx] == '':
            continue

        imageName = ''

        if tmp_jnt:
            if tmp_jnt == db_jnt_target:
                imageName = 'polyUltraShape.png'
            slot_label = f' {tmp_jnt.split("|")[-1]} '
        else:
            slot_label = ''
        cmds.menuItem(label=slot_label, radialPosition=SlotMap[idx], image=imageName, sourceType='python',
                        command = core.cbt_cmd(self, action.cbt_marking_menu, 'act', idx))
        
        if slot_label:
            cmds.menuItem(radialPosition=SlotMap[idx], optionBox=True, sourceType='python',
                          command = core.cbt_cmd(self, action.cbt_marking_menu_option_box, 'act', idx))
    if self.var_target_jnt:
        cmds.menuItem(
            label='Reset transform', 
            image='CN_refresh.png',
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'reset_trs'))
        cmds.menuItem(
            label='Clear active slot', 
            image='kinRemove.png',
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'clear_act'))
        cmds.menuItem(divider=True)
    cmds.menuItem(
        label='Copy name', 
        image='pi-head.png',
        sourceType='python',
        command = core.cbt_cmd(self, action.cbt_marking_menu, 'copy_name'))
    cmds.menuItem(
        label='Copy attributes', 
        image='pi-add.png',
        sourceType='python', 
        command = core.cbt_cmd(self, action.cbt_marking_menu, 'copy_attr'))
        
    cmds.menuItem(label='OptionBox', image = option_icon[self.option_box], subMenu=True)
    cmds.menuItem(
        label='Focus', 
        checkBox=option_flag[0],
        sourceType='python',
        command = core.cbt_cmd(self, action.cbt_marking_menu_option_box, 'index', 0))
    cmds.menuItem(
        label='Reset', 
        checkBox=option_flag[1],
        sourceType='python',
        command = core.cbt_cmd(self, action.cbt_marking_menu_option_box, 'index', 1))
    cmds.menuItem(
        label='Clear', 
        checkBox=option_flag[2],
        sourceType='python',
        command = core.cbt_cmd(self, action.cbt_marking_menu_option_box, 'index', 2))
    
    cmds.setParent('..', menu=True)
    #kinAssumeAngle.png
    cmds.menuItem(divider=True)

    tmp_hi = f' {self.var_root_jnt.split("|")[-1]} ' if self.var_root_jnt else 'Hierarchy'
    tmp_hi_img = 'aic_mute.png' if self.flag_hierarchy else 'ghostingObjectTypeJoint.png'
    cmds.menuItem(
        label=tmp_hi, 
        image=tmp_hi_img,
        sourceType='python',
        command = core.cbt_cmd(self, action.cbt_marking_menu, 'hierarchy', 1))
    if self.var_root_jnt:
        cmds.menuItem(
            optionBox=True,
            sourceType='python', 
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'hierarchy', 0))

    cmds.menuItem(divider=True)
    if self.mm_option:
    #region Camera Settings
        cmds.menuItem(
            label='mini Me', 
            image='nucleus.svg',
            sourceType='python', 
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'mini_me'))
        cmds.menuItem(
            label='notepad', 
            image='sketchPlane.svg',
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'note_pad'))
        cmds.menuItem(divider=True)

        cmds.menuItem(label='Camera Settings', image='Exposure.png', subMenu=True)
        cmds.menuItem(
            label='Camera focus', 
            checkBox=self.cam_focus, 
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'cam_focus'))
        cmds.menuItem(d=True)
        cmds.menuItem(
            label='Hierarchy focus', 
            sourceType='python',
            checkBox=self.cam_hi,
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'cam_hi'))
        cmds.menuItem(
            label='Sliding camera', 
            checkBox=self.cam_slide,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'cam_slide'))
        cmds.menuItem(
            label='Animation camera', 
            checkBox=self.cam_anim,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'cam_anim'))
        cmds.menuItem(divider=True)
        cmds.menuItem(label='camera offset', bld=True ,enable=False)
        cmds.menuItem(divider=True)
        cmds.menuItem(
            label='5',
            bld=True ,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'cam_offset', 5.0))
        cmds.menuItem(
            label='10',
            bld=True ,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'cam_offset', 10.0))
        cmds.menuItem(
            label='15',
            bld=True ,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'cam_offset', 15.0))
        cmds.menuItem(
            label='20',
            bld=True ,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'cam_offset', 20.0))
        cmds.setParent('..', menu=True)

        #endregion

    #region Display Settings
        cmds.menuItem(label='Display Settings', image = 'out_holder.png', subMenu=True)
        cmds.menuItem(
            label='Display layer', 
            checkBox=self.display_layer,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'display_layer'))
        cmds.menuItem(
            label='Local axis', 
            checkBox=self.local_axis,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'local_axis'))
        cmds.menuItem(
            label='CrazyBox msg', 
            checkBox=self.cbt_msg,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'cbt_msg'))
        cmds.menuItem(
            label='CrazyBox gizmo', 
            checkBox=self.cbt_gizmo,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'cbt_gizmo'))
        cmds.setParent('..', menu=True)

        #endregion
        
        cmds.menuItem(divider=True)
        cmds.menuItem(label='Override Mode', bld=True ,enable=False)
        cmds.menuItem(divider=True)

    #region markingMenu
        cmds.menuItem(label='Marking Menu', image='ghost.png', subMenu=True)
        cmds.menuItem(
            label='Override', 
            checkBox=self.popUp_chk,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'popUp_chk'))
        cmds.menuItem(divider=True)
        cmds.menuItem(
            label='Respect context',
            enable=self.popUp_chk,
            checkBox=self.popUp_cntx,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'popUp_cntx'))
        cmds.setParent('..', menu=True)
        #endregion

    #region Fit View
        cmds.menuItem(label='Fit View', image='Camera.png', subMenu=True)
        cmds.menuItem(
            label='Override FitView',
            checkBox=self.focus_chk,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'focus_chk'))
        cmds.menuItem(divider=True)
        cmds.menuItem(
            label='Selected first',
            enable=self.focus_chk,
            checkBox=self.focus_jnt_first,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'focus_jnt_first'))
        cmds.menuItem(
            label='Respect context',
            enable=self.focus_chk,
            checkBox=self.focus_cntx,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'focus_cntx'))
        cmds.menuItem(
            label='alt FitView',
            enable=self.focus_chk,
            checkBox=self.focus_alt,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'focus_alt'))
        cmds.setParent('..', menu=True)
        #endregion

    #region Implicit transform
        cmds.menuItem(label='Implicit transform', image='HIKCustomRigToolTranslate.png', subMenu=True)
        cmds.menuItem(
            label='Translate',
            bld=True, 
            checkBox=self.translate_chk,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'translate_chk'))
        cmds.menuItem(divider=True)
        cmds.menuItem(
            label='Respect context',
            enable=self.translate_chk,
            checkBox=self.translate_cntx,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'translate_cntx'))
        cmds.menuItem(divider=True)
        cmds.menuItem(
            label='Rotate',
            bld=True, 
            checkBox=self.rotate_chk,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'rotate_chk'))
        cmds.menuItem(divider=True)
        cmds.menuItem(
            label='Respect context',
            enable=self.rotate_chk,
            checkBox=self.rotate_cntx,
            sourceType='python',
            command = core.cbt_cmd(self, action.cbt_marking_menu, 'rotate_cntx'))
        
        cmds.setParent('..', menu=True)
    cmds.menuItem(
        label='- option -', 
        image='advancedSettings.png',
        sourceType='python',
        command=lambda *val: setattr(self, 'mm_option', not self.mm_option))
    #endregion

def marking_menu_RMB(self, mm_parent, cntx):
    import cbt_core as core
    cmds.popupMenu(
        '_cbt_popUp_m_RMB_', markingMenu=True, button=3,
        allowOptionBoxes=True, 
        parent = mm_parent,
        pmc = lambda *val: action.cbt_mm_check(self, *val),
        alt = False, ctl=False, sh=False
        )
    SlotMap = ('W', 'NW', 'N', 'NE', 'E', 'SE', 'S', 'SW')

    db_jnt_target = self.var_target_jnt

    for idx in range(8):
        tmp_jnt = self.var_slots_jnt[idx]
        
        if SlotMap[idx] == '':
            continue
        imageName = ''

        if tmp_jnt:
            if tmp_jnt == db_jnt_target:
                imageName = 'polyUltraShape.png'
            slot_label = f' {tmp_jnt.split("|")[-1]} '
        else:
            slot_label = ''
        if slot_label and cntx in ('art', 'ngst2'):
            imageName = 'kinJoint.png'
            cmds.menuItem(label=slot_label, radialPosition=SlotMap[idx], image=imageName, sourceType='python',
                            command = core.cbt_cmd(self, action.cbt_marking_menu, 'act_rmb', idx))
        else:
            cmds.menuItem(label=slot_label, radialPosition=SlotMap[idx], image=imageName, sourceType='python',
                            command = core.cbt_cmd(self, action.cbt_marking_menu, 'act', idx))
        
        if slot_label:
            cmds.menuItem(radialPosition=SlotMap[idx], optionBox=True, sourceType='python',
                          command = core.cbt_cmd(self, action.cbt_marking_menu_option_box, 'act_rmb', idx))
    cmds.menuItem(
        label='Last tool', 
        image='toolSettings.png',
        sourceType = 'mel',
        command= 'global string $gNonSacredTool; if ($gNonSacredTool != "") {ctxCompletion;  setToolTo $gNonSacredTool;}')
    cmds.menuItem(divider=True)
    cmds.menuItem(
        label='mini Me', 
        image='nucleus.svg',
        sourceType='python',
        command = core.cbt_cmd(self, action.cbt_marking_menu, 'mini_me'))
    cmds.menuItem(
        label='notepad', 
        image='sketchPlane.svg', 
        sourceType='python',
        command = core.cbt_cmd(self, action.cbt_marking_menu, 'note_pad'))
    cmds.menuItem(divider=True)

    option_flag= {0:False, 1: False, 2: False}
    option_icon = {0:'pi-head.png', 1: 'pi-add.png', 2: 'delete.png'}
    option_flag[self.option_box_rmb] = True
    cmds.menuItem(label='OptionBox', image = option_icon[self.option_box_rmb], subMenu=True)
    cmds.menuItem(
        label='Copy name', 
        checkBox=option_flag[0],
        sourceType='python',
        command = core.cbt_cmd(self, action.cbt_marking_menu_option_box, 'index_rmb', 0))
    cmds.menuItem(
        label='Copy attributes', 
        checkBox=option_flag[1],
        sourceType='python',
        command = core.cbt_cmd(self, action.cbt_marking_menu_option_box, 'index_rmb', 1))
    cmds.setParent('..', menu=True)
    cmds.menuItem(divider=True)
    cmds.menuItem(
        label='SelectTool', 
        image='selectObject.png',
        sourceType = 'mel',
        command= 'SelectTool')
    cmds.menuItem(
        label='MoveTool', 
        image='move_M.png',
        sourceType = 'mel',
        command= 'MoveTool')
    cmds.menuItem(
        label='RotateTool', 
        image='rotate_M.png',
        sourceType = 'mel',
        command= 'RotateTool')