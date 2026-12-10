# ==============================================================================
# CrazyBox Tools (v0.01) for Autodesk Maya
# Copyright (c) 2026 [Garpich]. All rights reserved.
#
# License: Free for personal, educational, and studio production use.
#          Selling or redistributing this tool (or derivatives) for profit
#          is strictly prohibited. See LICENSE file for full terms.
# Official Repository: https://github.com/Garpich/CrazyBox
# ==============================================================================
from PySide6 import QtCore

def variable(self):
    #-----------# text #-----------#
    self.txt_no_select = '[CrazyBox]: Joint not selected'
    self.txt_creat_db_node = '[CrazyBox]: Created DB node'
    self.txt_settings_msg = 'CrazyBox: A tool for the fallen goddess. Pure dark side, pure hardcore.\n' \
    
    self.debug_border = False

    self.spy_on = None
    self._agent_47_ = False
    self._restart_ = False

    self.db_mfn = None
    self.db_h_mobj = None

    self.mouse_global_pos = None


    self._context_jb_index = None
    self._undo_jb_index = None
    self._redo_jb_index = None
    self._new_scene_jb_index = None
    self._open_scene_jb_index = None
    self.current_maya_context = None

    self._local_pos_ = None
    #-----------# timer and eventFilter #-----------#
    self._active_viewport_wid_ = None
    self._pending_widget_ = None
    self.model_panel_name = None

    self.last_ui_time = 0.0
    self.last_maya_time = 0.0

    #-----------# undo chank #-----------#
    self.undo_chunk_open = False
    self.press_LMB = False
    self.press_RMB = False
    self.press_MMB = False
    self.active_fp_axis = None

    #-----------# sub win #-----------#
    self.can_move = False
    self.sub_cbt_win = None
    self.sub_bckgr_widget = None
    self.sub_menu_xyz = None

    self.sub_key_press = False
    self.sub_in = False

    self.wid_invert_sub_chck = {
        'translate': {'X': None, 'Y': None, 'Z': None},
        'rotate': {'X': None, 'Y': None, 'Z': None},
        'scale': {'X': None, 'Y': None, 'Z': None}
        }
    self.wid_scrubber_sub_cbt = {
        'translate': {'X': None, 'Y': None, 'Z': None},
        'rotate': {'X': None, 'Y': None, 'Z': None},
        'scale': {'X': None, 'Y': None, 'Z': None}
        }

    #-----------# _notepad_ #-----------#
    self.notepad_cbt = None
    self.notepad_text = None

    self.notepad_opacity_anim=None
    self.resize_on = False

    #-----------# fake panel #-----------#
    self.fake_panel_wid = None
    self.popup_show = False
    self.active_fp_key = None

    self.gizmo_X = None
    self.gizmo_Y = None
    self.gizmo_Z = None
    self.gizmo_curv_X = None
    self.gizmo_curv_Y = None
    self.gizmo_curv_Z = None
    self.gizmo_root = None
    self.gizmo_root_h = None
    self.gizmo_plug = None
    self.gizmo_arrow = None
    self.start_pose_gizmo = 0.0

    #-----------# scrabing #-----------#
    self._accum_dx = 0
    self.multiply = 1
    self.var_sub_value = 0.0
    self.var_start_value = 0

    
    #-----------#!>  hotkey  <!#-----------#
    self.key_popUp_key = QtCore.Qt.Key.Key_Q
    self.key_focus_key = QtCore.Qt.Key.Key_F
    self.key_translate_key = QtCore.Qt.Key.Key_W
    self.key_rotate_key = QtCore.Qt.Key.Key_E

    #-----------#!>  VAR  <!#-----------#
    self.tmp_value = None

    self.var_sizeArrBtn = 10
    self.var_slots_jnt = ['']*self.var_sizeArrBtn

    self.var_target_jnt = ''
    self.var_target_index = -1

    self.var_startPose = {
        'translate': {'X': 0.0, 'Y': 0.0, 'Z': 0.0},
        'rotate': {'X': 0.0, 'Y': 0.0, 'Z': 0.0},
        'scale': {'X': 1.0, 'Y': 1.0, 'Z': 1.0}
        }
    self.var_invert_data = {
        'translate': {'X': False, 'Y': False, 'Z': False}, 
        'rotate': {'X': False, 'Y': False, 'Z': False}
        }


    self.var_root_jnt = ''
    self.var_cached_root = ''
    self.flag_hierarchy = False

    self.var_base_sens = None
    self.var_translate_sens = 0
    self.var_rotate_sens = 0
    self.var_scale_sens = 0

    #-----------# camera var and settings #-----------#
    self.var_layer_name = 'CrazyBoxJntLayer'

    self.mobj_h_target_cam = None
    self.mobj_target_cam = None

    #-----------#   ui var   #-----------#
    self.wid_scrubber = None
    self.flag_scale_panel = False

    #-----------#   for UI   #-----------#
    self.wid_header_btn = None
    self.menu_header_flag = True

    self.wid_scrubber_cbt = {'translate': {}, 'rotate': {}, 'scale': {}}
    self.wid_invert_chck = {'translate': {}, 'rotate': {}, 'scale': {}}
    self.wid_lineEdit_cbt = {'translate': {}, 'rotate': {}, 'scale': {}}

    self.wid_tab_slotBtn = [None]*(self.var_sizeArrBtn)
    self.wid_tab_saveBtn = [None]*(self.var_sizeArrBtn)
    self.wid_tab_resetBtn = [None]*(self.var_sizeArrBtn)
    self.wid_tab_clearBtn = [None]*(self.var_sizeArrBtn)
    self.wid_sens = {'Translate': None, 'Rotate': None, 'Scale': None}
    self.wid_modif = {'Shift': None, 'Ctrl': None, 'Alt': None}

    self.wid_implicit_btn = {}
    self.wid_imp_label = {}
    for transform in ('translate', 'rotate'):
        self.wid_implicit_btn[transform] = {}
        self.wid_imp_label[transform] = {}
        for mouse_key in ('LB', 'MB', 'RB'):
            self.wid_imp_label[transform][mouse_key] = None
            self.wid_implicit_btn[transform][mouse_key] = None

    self.wid_hierarchy_btn = None

    #--- settings ---#
    self.wid_trs_hi_check_box = None

    #---- Camera sttgs wid ui ---
    self.wid_layer_check_box = None
    self.wid_axis_check_box = None
    self.wid_msg_check_box = None
    self.wid_gizmo_check_box = None

    self.wid_camera_focus = None
    self.wid_camera_slide_f = None
    self.wid_camera_hi_f = None
    self.wid_camera_anim = None
    self.wid_camera_fit = None
    self.wid_cam_fitF_lineEdite = None
    self.wid_cam_offset_lineEdite = None
    self.wid_cam_speed_lineEdite = None
    self.wid_camera_offset = None

    self.wid_re_save_check_box = None
    self.wid_new_save_check_box = None
    self.wid_cl_reset_check_box = None
    self.wid_sl_art_check_box = None
    self.wid_copy_past_check_box = None
    self.wid_art_save_check_box = None
    self.wid_slot_menu_check_box = None
    self.wid_copy_act_check_box = None
    self.wid_copy_attr_check_box = None
    self.wid_copy_scale_check_box = None

    self.wid_focus_check_box = None
    self.wid_focus_key_field = None
    self.wid_focus_alt_check_box = None
    self.wid_focus_jnt_check_box = None
    self.wid_focus_cntx_check_box = None
    self.wid_focus_cntx_field = None

    self.wid_translate_check_box = None
    self.wid_sub_translate_check_box = None
    self.wid_translate_layout = None
    self.wid_translate_key_field = None

    self.wid_translate_cntx  = None
    self.wid_translate_cntx_t  = None
    
    self.wid_rotate_check_box = None
    self.wid_sub_rotate_check_box = None

    self.wid_rotate_layout = None
    self.wid_rotate_mouse_layout = None
    self.wid_rotate_key_field = None

    self.wid_rotate_cntx  = None
    self.wid_rotate_cntx_t  = None
    self.wid_rotate_fast_tap  = None


    self.wid_key_popUp_field = None
    self.wid_popUp_check_box = None
    self.wid_popUp_cntx_check_box = None
    self.wid_popUp_cntx_field = None

    #------------------------------------#

    self.index_xyz_map = {'X': 0, 'Y': 1, 'Z': 2}
    mode_map(self)


def sys_var(self):
    for key_db, data in self.checkbox_mode_map.items():
        setattr(self, key_db, data[0])

def mode_map(self):
    self.checkbox_mode_map = {
        'cam_focus': [False, 'bool', self.wid_camera_focus, None, None],
        'cam_slide': [False, 'bool', self.wid_camera_slide_f, None],
        'cam_hi': [True, 'bool', self.wid_camera_hi_f, None], 
        'cam_anim': [True, 'bool', self.wid_camera_anim, None],
        'cam_fitf': (0.9, 'float', self.wid_camera_fit),
        'cam_offset':  (15, 'float', self.wid_camera_offset),
        'cam_speed': (0.5, 'float', self.wid_cam_speed_lineEdite),

        're_save': (False, 'bool', self.wid_re_save_check_box),
        'new_re_save': (True, 'bool', self.wid_new_save_check_box),
        'clear_reset': (True, 'bool', self.wid_cl_reset_check_box),

        'display_layer': (True, 'bool', self.wid_layer_check_box),
        'local_axis': (True, 'bool', self.wid_axis_check_box),
        'cbt_msg': (True, 'bool', self.wid_msg_check_box),
        'msg_pos': ('topCenter', 'string', ),
        'cbt_gizmo': (True, 'bool', self.wid_gizmo_check_box),
        'mm_option': (False, 'bool', None),

        'art_select': (True, 'bool', self.wid_sl_art_check_box),
        'art_save': (True, 'bool', self.wid_art_save_check_box),

        'copy_past': (True, 'bool', self.wid_copy_past_check_box),
        'copy_past_act': (False, 'bool', self.wid_copy_act_check_box),
        'copy_attr': (False, 'bool', self.wid_copy_attr_check_box),
        'copy_scale': (False, 'bool', self.wid_copy_scale_check_box),

        'slot_menu': (False, 'bool', self.wid_slot_menu_check_box),

        #sub Menu
        'sub_opacity': (False, 'bool', None),
        'sub_pos' : ([0, 0], 'short2', None),
        'sub_tab_index' : (0, 'int', None),
        'notepad_opacity': (False, 'bool', None),
        'notepad_pos': ([0, 0], 'short2', None),
        'notepad_size':([250, 200], 'short2', None),

        #sensitivity/Modifier
        'sensitivity': ([0.15, 1.5, 0.01], 'double3', None),
        'modifier': ([0.25, 0.05, 2.5], 'double3', None),

        'popUp_chk': [False, 'bool', self.wid_popUp_check_box, None],
            'popUp_key': ('q', 'string', self.wid_key_popUp_field),
            'popUp_cntx': (False, 'bool', self.wid_popUp_cntx_check_box),
            'popUp_cntx_t': ('selectSuperContext', 'string', self.wid_popUp_cntx_field),
            'option_box': (2, 'int', None),
            'option_box_rmb': (0, 'int', None),

        'focus_chk': [False, 'bool', self.wid_focus_check_box, None],
            'focus_alt': (True, 'bool', self.wid_focus_alt_check_box),
            'focus_key': ('f', 'string', self.wid_focus_key_field),
            'focus_jnt_first': (True, 'bool', self.wid_focus_jnt_check_box),
            'focus_cntx': (False, 'bool', self.wid_focus_cntx_check_box),
            'focus_cntx_t': ('ngst2PaintContext', 'string', self.wid_focus_cntx_field),

        'translate_chk': [False, 'bool', self.wid_translate_check_box, None],
            'translate_key': ('w', 'string', self.wid_translate_key_field),
            'translate_cntx': (False, 'bool', self.wid_translate_cntx),
            'translate_cntx_t': ('moveSuperContext', 'string', self.wid_translate_cntx_t),

            'translate_RB': ('Y', 'string', None),
            'translate_LB': ('X', 'string', None),
            'translate_MB': ('Z', 'string', None),

        'rotate_chk': [False, 'bool', self.wid_rotate_check_box, None],
            'rotate_key': ('e', 'string', self.wid_rotate_key_field),
            'rotate_cntx': (False, 'bool', self.wid_rotate_cntx),
            'rotate_cntx_t': ('RotateSuperContext', 'string', self.wid_rotate_cntx_t),

            'rotate_RB': ('Y', 'string', None),
            'rotate_LB': ('X', 'string', None),
            'rotate_MB': ('Z', 'string', None)
    
    }
