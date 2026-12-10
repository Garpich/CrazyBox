# ==============================================================================
# CrazyBox Tools (v0.01) for Autodesk Maya
# Copyright (c) 2026 [Garpich]. All rights reserved.
#
# License: Free for personal, educational, and studio production use.
#          Selling or redistributing this tool (or derivatives) for profit
#          is strictly prohibited. See LICENSE file for full terms.
# Official Repository: https://github.com/Garpich/CrazyBox
# ==============================================================================

import os
import sys
import time
from maya import cmds
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin
from PySide6 import QtCore, QtGui, QtWidgets
import importlib

#region debug
DEBUG = False
if DEBUG:
    cbt_current_dir = "E:/GitHub/CrazyBoxTools"
else:
    cbt_current_dir = os.path.dirname(os.path.abspath(__file__))

if cbt_current_dir not in sys.path:
    sys.path.append(cbt_current_dir)

if DEBUG:
    CBT_MODULES = ('cbt_var', 'cbt_db', 'cbt_qt_element', 'cbt_qss', 'cbt_ui_build', 'cbt_action', 'cbt_core')
    print("[CrazyBox]: Debug mode enabled. Reloading memory...")
    for mod_name in CBT_MODULES:
        if mod_name in sys.modules:
            try:
                importlib.reload(sys.modules[mod_name])
            except Exception:
                pass
#endregion 

import cbt_var
import cbt_db as db
import cbt_qt_element as ui_qt
import cbt_ui_build as ui_build
import cbt_qss
import cbt_action as action
import cbt_core as core

MAYA_MAIN_WINDOW = None
def maya_main_win():
    global MAYA_MAIN_WINDOW
    try:
        if MAYA_MAIN_WINDOW and MAYA_MAIN_WINDOW.objectName() != 'MayaWindow':
            MAYA_MAIN_WINDOW = None
    except RuntimeError:
        MAYA_MAIN_WINDOW = None

    if MAYA_MAIN_WINDOW is None:
        for widget in QtWidgets.QApplication.topLevelWidgets():
            if widget.objectName() == 'MayaWindow':
                MAYA_MAIN_WINDOW = widget
                break
        widget = None
    return MAYA_MAIN_WINDOW
maya_main_win()

        #   for next: 
        #
        #   db.main_ref = weakref.ref(self) ?
        #   mobj / h_mobj - like var type  (for None)
        #   checkbox_mode_map ? (camera_mode_map, hotkey_mode_map, or checkbox_mode_map. button_mode_map, etc.)
        #   special button! (comand, no self.wid.. , etc.) ?
        #   new cbt_sys_def (?) for cycles, and other 'sys' func
        #   
        #   for notepad: special smbl for groupe avtion (?) (maybe #!{ bal bal } )
        #   undo for cbt action - on/off chekbox? -nah
        #
        #   fitview (for camera force focus - ignore slide option)
        #   fitview: f - joint focus / f + shift - hierarchy jnt focus (without sliding) ?
        #   base sys func for chek objExists with fix btn UI
        #   general checkbox for on/off hotkeys! (and save other in optinVar)
        #   cbt_cmd vs lambda 

class CrazyBoxTools(MayaQWidgetDockableMixin, QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        
        self.main_version = '0.01'
        self.sf = ui_qt._dpi_sf_

        cbt_var.variable(self)
        cbt_var.sys_var(self)
        db.start_db(self)

        db.settings(self, 'load')
        core.hotkey_init(self)
        #action.main_app = self

        self.f_script_job('end')
        self.f_kill_wid(('CrazyBox_sub_v01_ID_', '_cbt_fake_panel_', '_crazybox_notepad_'))

        self.setObjectName(db.obj_main_name)
        self.setWindowTitle('CrazyBox Tools')
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.ClickFocus)
        self.setMinimumWidth(300*self.sf)

        #-----------# timer and eventFilter #-----------#
        self.switch_timer = QtCore.QTimer(self)
        self.switch_timer.setSingleShot(True)
        self.switch_timer.setInterval(50)
        self.switch_timer.timeout.connect(self.f_apply_focus_change)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose, True)

        self.undo_redo_timer = QtCore.QTimer(self)
        self.undo_redo_timer.setSingleShot(True)
        self.undo_redo_timer.setInterval(20)
        self.undo_redo_timer.timeout.connect(self.f_ui_refresh)

        self.setStyleSheet(cbt_qss.qss)

        ui_build.cbt_main(self)
        cbt_var.mode_map(self)
        self.f_script_job('start')
        self.f_spy_state_MAYA()
        self.f_ui_refresh()
        self.current_maya_context = cmds.currentCtx()

        

#-------------# SPY #-------------#
    #region SPY
    def f_agent_47_cleanup(self):
        self._agent_47_ = False
        print('[CrazyBox]: agent_47 cleanup')
        if self.wid_scrubber:
            self.wid_scrubber.setDown(False)
        if self.undo_chunk_open:
            try:
                cmds.undoInfo(closeChunk=True)
            except RuntimeError:
                pass
            self.undo_chunk_open = False
        
        while QtWidgets.QApplication.overrideCursor() is not None:
            QtWidgets.QApplication.restoreOverrideCursor()

        self.active_fp_axis = None
        self.active_fp_key = None
        self.press_LMB = self.press_RMB = self.press_MMB = False
        core.gizmo_soft_kill(self)
        self.fp_safe_close()

    def f_on_focus_changed(self, old_widget, new_widget):
        self._pending_widget_ = new_widget
        self.switch_timer.start()
        
    def f_check_change(self, widget):
        try:
            if 'modelPanel' in widget.objectName():
                self.model_panel_name = widget.objectName()
                return widget
            focus_parent = widget.parent()
            
            if focus_parent:
                if 'modelPanel' in focus_parent.objectName():
                    self.model_panel_name = focus_parent.objectName()
                    return widget
                
                focus_parent_p = focus_parent.parent()
                if focus_parent_p and 'modelPanel' in focus_parent_p.objectName():
                    self.model_panel_name = focus_parent_p.objectName()
                    return widget
        except RuntimeError as error: 
            print(f'[CrazyBox #cbt-001]: {error}')
            self.model_panel_name = ''
            return None
        self.model_panel_name = ''
        return None

    def f_apply_focus_change(self):
        if self._pending_widget_ in (self.sub_cbt_win, self.fake_panel_wid, self.sub_menu_xyz, self.notepad_cbt):
            return
        new_widget = self._pending_widget_
        if not new_widget:
            return
        vp_wid = self.f_check_change(new_widget)

        if vp_wid != self._active_viewport_wid_:
            if self._active_viewport_wid_:
                try:
                    self._active_viewport_wid_.removeEventFilter(self)
                except RuntimeError as error:
                    print(f'[CrazyBox #cbt-002]: {error}')
                finally:
                    self._active_viewport_wid_ = None

            if vp_wid:
                try:
                    vp_wid.installEventFilter(self)
                    self._active_viewport_wid_ = vp_wid
                except RuntimeError as error:
                    print(f'[CrazyBox #cbt-003]: {error}')

    def f_tracker_toggle(self):
        tmp_spy_on = bool(self.popUp_chk or self.focus_chk or self.translate_chk or self.rotate_chk)

        app = QtWidgets.QApplication.instance()
        handler_attr = '_crazybox_focus_handler_'

        if self.spy_on != tmp_spy_on:
            self.spy_on = tmp_spy_on
            old_handler = getattr(app, handler_attr, None)
            if old_handler:
                try:
                    app.focusChanged.disconnect(old_handler)
                except RuntimeError as error: 
                    print(f'[CrazyBox #cbt-004]: {error}')
                setattr(app, handler_attr, None)

            if self.spy_on:
                if self.fake_panel_wid:
                    self.fake_panel_wid.close()
                    self.fake_panel_wid = None

                app.focusChanged.connect(self.f_on_focus_changed)
                setattr(app, handler_attr, self.f_on_focus_changed)
            else:
                if self._active_viewport_wid_:
                    try:
                        self._active_viewport_wid_.removeEventFilter(self)
                    except RuntimeError as error: 
                        print(f'[CrazyBox #cbt-005]: {error}')
                    self._active_viewport_wid_ = None

    def f_spy_state_MAYA(self):
        app = QtWidgets.QApplication.instance()
        handler_attr = '_crazybox_spy_state_MAYA_'
        old_handler = getattr(app, handler_attr, None)
        if old_handler:
            try:
                app.applicationStateChanged.disconnect(old_handler)
            except RuntimeError as error: 
                print(f'[CrazyBox #cbt-006]: {error}')
            setattr(app, handler_attr, None)

        app.applicationStateChanged.connect(self.f_maya_state_changed)
        setattr(app, handler_attr, self.f_maya_state_changed)

    def f_maya_state_changed(self, state):
        if state != QtCore.Qt.ApplicationState.ApplicationActive:
            for wid_mm in QtWidgets.QApplication.topLevelWidgets():
                if wid_mm.objectName() == 'markingMenuWindow' and wid_mm.isVisible():
                    global_pos_pt = QtGui.QCursor.pos()
                    try:
                        local_pos = QtCore.QPointF(wid_mm.mapFromGlobal(global_pos_pt))
                        global_pos = QtCore.QPointF(global_pos_pt)
                        event = QtGui.QMouseEvent(
                            QtCore.QEvent.Type.MouseButtonRelease,
                            local_pos,
                            global_pos,
                            QtCore.Qt.MouseButton.LeftButton,
                            QtCore.Qt.MouseButton.NoButton,
                            QtCore.Qt.KeyboardModifier.NoModifier
                        )
                        QtWidgets.QApplication.sendEvent(wid_mm, event)
                        print(f'[CrazyBox]: close {wid_mm}')
                        break
                    except RuntimeError as error:
                        print(f'[CrazyBox #cbt-015]: {error}')
        if self._agent_47_:
            self.f_agent_47_cleanup()
    #endregion
#-------------# sub win #-------------#
    #region sub
    def _sub_cbt_(self):
        if self._active_viewport_wid_:
            self._active_viewport_wid_.setFocus(QtCore.Qt.FocusReason.MouseFocusReason)

        parent_maya = maya_main_win()
        sub_wid = QtWidgets.QDialog(parent=parent_maya)
        sub_wid.setWindowTitle('CrazyBox: mini me')
        sub_wid.setObjectName(db.obj_sub_name)
        sub_wid.setWindowFlags(QtCore.Qt.WindowType.Window | QtCore.Qt.WindowType.FramelessWindowHint)
        sub_wid.setAttribute(QtCore.Qt.WA_TranslucentBackground, True)
        sub_wid.resize(250*self.sf, 200)
        sub_wid.setStyleSheet(self.styleSheet())
        
        self.opacity_anim = QtCore.QPropertyAnimation(sub_wid, QtCore.QByteArray(b"windowOpacity"))
        self.opacity_anim.setDuration(300)
        if not self.sub_opacity: sub_wid.setWindowOpacity(0.5)
        
        shadow = QtWidgets.QGraphicsDropShadowEffect(sub_wid)
        shadow.setBlurRadius(15)
        shadow.setColor(QtGui.QColor(0, 0, 0, 160))
        shadow.setOffset(0, 3)

        #region sub event init
        sub_wid.enterEvent = self.sub_event_enter
        sub_wid.leaveEvent = self.sub_event_leave
        sub_wid.closeEvent = self.sub_event_close

        sub_wid.mousePressEvent = self.sub_event_m_press
        sub_wid.mouseReleaseEvent = self.sub_event_m_release
        sub_wid.mouseMoveEvent = self.sub_event_m_move
        sub_wid.keyPressEvent = self.sub_event_k_press
        sub_wid.keyReleaseEvent = self.sub_event_k_release
        self.sub_cbt_win = sub_wid
        #endregion
        
        main_layout = ui_qt.layout_cbt('v', 10, 10, 10, 10, 0, wid_parent=sub_wid)
        self.sub_bckgr_widget = ui_qt.widget_cbt(objName='subBody', parent=main_layout)
        self.sub_bckgr_widget.setGraphicsEffect(shadow)

        sub_layout = ui_qt.layout_cbt('v', spacing = 0, wid_parent=self.sub_bckgr_widget)
        self.sub_header_widget = ui_build.sub_header(self)
        sub_layout.addWidget(self.sub_header_widget)
        
        ui_qt.separator_cbt(sub_layout)
        content_container = ui_qt.widget_cbt(parent=sub_layout)
        content_layout = ui_qt.layout_cbt('v', 8, 4, 8, 8, spacing=12, wid_parent=content_container)

        content_layout.addWidget(ui_build.sub_tab(self))

        if self.sub_pos[0] > 25 and self.sub_pos[1] > 25:
            sub_wid.move(*self.sub_pos)
        self.sub_cbt_win.show()

    #region sub event

    def sub_event_enter(self, event):
        self.can_move = False
        self.sub_key_press = False
        self.sub_in = True
        self.sub_menu_xyz = None
        self.sub_cbt_win.activateWindow()
        self.sub_cbt_win.setFocus(QtCore.Qt.FocusReason.MouseFocusReason)
        core.toggle_opacity(self, 'enter', 'sub')

    def sub_event_leave(self, *event):
        self.sub_in = False
        if not self.sub_key_press:
            QtCore.QTimer.singleShot(0, self.sub_event_lost_focus)
        if self.sub_menu_xyz:
            return
        core.toggle_opacity(self, 'leave', 'sub')

    def sub_event_lost_focus(self):
        global_pos = QtGui.QCursor.pos()
        widget = QtWidgets.QApplication.widgetAt(global_pos)
        try:
            if widget:
                widget.activateWindow()
                widget.setFocus(QtCore.Qt.FocusReason.MouseFocusReason)
                widget = None
        except RuntimeError:
            pass

    def sub_event_m_press(self, event):
        event.accept()

    def sub_event_m_release(self, event):
        event.accept()

    def sub_event_m_move(self, event):
        event.accept()

    def sub_event_k_press(self, event):
        if QtWidgets.QApplication.mouseButtons() != QtCore.Qt.NoButton:
            return
        event.accept()
        if event.isAutoRepeat() or not self.sub_in:
            return
        event_key = event.key()

        if event_key == self.key_popUp_key:
            self.active_fp_key = event_key
            self.sub_key_press = True
            self._fake_panel_(mode='sub', act_type='popup')

        elif event_key == self.key_focus_key:
            self.active_fp_key = event_key
            action.fit_view(self, impact=False)

        elif event_key == self.key_translate_key:
            self.active_fp_key = event_key
            self._fake_panel_('sub', 'translate')
            self.sub_key_press = True

        elif event_key == self.key_rotate_key:
            self.active_fp_key = event_key
            self._fake_panel_('sub', 'rotate')
            self.sub_key_press = True

        elif event_key == QtCore.Qt.Key.Key_Escape:
            self.sub_safe_close()

    def sub_event_k_release(self, event):
        if QtWidgets.QApplication.mouseButtons() != QtCore.Qt.NoButton:
            return
        if self.sub_key_press == True:
            event.accept()
        else:
            QtWidgets.QDialog.keyReleaseEvent(self.sub_cbt_win, event)

    def sub_safe_close(self):
        if self.sub_cbt_win:
            self.sub_cbt_win.close()

    def sub_event_close(self, event):
        #self.sub_pos = (self.sub_cbt_win.pos().x(), self.sub_cbt_win.pos().y())
        self.sub_cbt_win.deleteLater()
        self.sub_cbt_win = None
        for tmp_key in ('translate_chk', 'rotate_chk', 'cam_anim', 'cam_slide', 
                        'cam_hi', 'focus_chk', 'popUp_chk'):
            self.checkbox_mode_map[tmp_key][3] = None

        self.checkbox_mode_map['cam_focus'][4] = None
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
        event.accept()
    #endregion
    #endregion

    #region notepad
    def _notepad_ (self):
        def close(event):
            self.notepad_text = note_wid.toPlainText()
            self.notepad_cbt.deleteLater()
            self.notepad_cbt = None
            event.accept()

        def enter(event):
            self.notepad_pos = (self.notepad_cbt.pos().x(), self.notepad_cbt.pos().y())
            core.toggle_opacity(self, 'enter', 'note')

        def leave(event):
            self.resize_on = False
            core.toggle_opacity(self, 'leave', 'note')
            self.notepad_text = note_wid.toPlainText()

        def tracking(event):
            pos = event.position().toPoint()
            w_note = self.notepad_size[0]
            h_note = self.notepad_size[1]
            current_cursor = notepad_wid.cursor().shape()

            if not self.resize_on and pos.y() > h_note - px_12 and pos.x() > w_note - px_12:
                self.resize_key = 'foot_r'
                if current_cursor != QtCore.Qt.CursorShape.SizeFDiagCursor:
                    notepad_wid.setCursor(QtCore.Qt.CursorShape.SizeFDiagCursor)
            elif not self.resize_on and  pos.y() > h_note - px_12:
                self.resize_key = 'height_f'
                if current_cursor != QtCore.Qt.CursorShape.SizeVerCursor:
                    notepad_wid.setCursor(QtCore.Qt.CursorShape.SizeVerCursor)
            elif not self.resize_on and  pos.x() > w_note - px_12:
                self.resize_key = 'width_r'
                if current_cursor != QtCore.Qt.CursorShape.SizeHorCursor:
                    notepad_wid.setCursor(QtCore.Qt.CursorShape.SizeHorCursor)
            elif not self.resize_on:
                self.resize_key = None
                notepad_wid.unsetCursor()

            if event.buttons() == QtCore.Qt.MouseButton.LeftButton:
                if self.resize_on:
                    current_time = time.perf_counter()
                    if current_time - self.last_ui_time < 0.008:
                        return
                    self.last_ui_time = current_time
                    value = event.globalPosition().toPoint() - self.mouse_global_pos

                    new_w = max(250*self.sf, w_note + value.x())
                    new_h = max(200*self.sf, h_note + value.y())

                    if self.resize_key == 'height_f':
                        notepad_wid.setFixedHeight(new_h)
                    elif self.resize_key == 'width_r':
                        notepad_wid.setFixedWidth(new_w)
                    elif self.resize_key == 'foot_r':
                        notepad_wid.setFixedWidth(new_w)
                        notepad_wid.setFixedHeight(new_h)

        def press(event):
            if event.button() == QtCore.Qt.MouseButton.LeftButton:
                self.mouse_global_pos = event.globalPosition().toPoint()
                self.notepad_size = (notepad_wid.width(), notepad_wid.height())
                self.resize_on = True

        def release(event):
            self.resize_on = False
            self.notepad_size = (notepad_wid.width(), notepad_wid.height())

        def enter_body(event):
            self.resize_on = False
            notepad_wid.unsetCursor()

        px_12 = 12*self.sf

        parent_maya = maya_main_win()
        notepad_wid = QtWidgets.QDialog(parent=parent_maya)
        notepad_wid.setWindowTitle('CrazyBox: notepad')
        notepad_wid.setObjectName('_crazybox_notepad_')
        notepad_wid.setWindowFlags(QtCore.Qt.WindowType.Window | QtCore.Qt.WindowType.FramelessWindowHint)
        notepad_wid.setAttribute(QtCore.Qt.WA_TranslucentBackground, True)

        if self.notepad_size[0] < 250*self.sf and self.notepad_size[1] < 200*self.sf:
            self.notepad_size = (250*self.sf, 200*self.sf)
        notepad_wid.resize(*self.notepad_size)

        notepad_wid.setStyleSheet(self.styleSheet())

        self.notepad_opacity_anim = QtCore.QPropertyAnimation(notepad_wid, QtCore.QByteArray(b"windowOpacity"))
        self.notepad_opacity_anim.setDuration(300)
        if not self.notepad_opacity: notepad_wid.setWindowOpacity(0.5)
        
        shadow = QtWidgets.QGraphicsDropShadowEffect(notepad_wid)
        shadow.setBlurRadius(15)
        shadow.setColor(QtGui.QColor(0, 0, 0, 160))
        shadow.setOffset(0, 3)

        notepad_wid.enterEvent = enter
        notepad_wid.leaveEvent = leave
        notepad_wid.closeEvent = close
        notepad_wid.setMouseTracking(True)
        notepad_wid.mouseMoveEvent = tracking
        notepad_wid.mousePressEvent = press
        notepad_wid.mouseReleaseEvent = release
        self.notepad_cbt = notepad_wid

        main_layout = ui_qt.layout_cbt('v', 12, 12, 12, 12, 0, wid_parent=notepad_wid)
        bckgr_widget = ui_qt.widget_cbt(objName='subBody', parent=main_layout)
        bckgr_widget.setGraphicsEffect(shadow)
        bckgr_widget.enterEvent = enter_body

        note_layout = ui_qt.layout_cbt('v', spacing = 0, wid_parent=bckgr_widget)
        
        header_widget = ui_build.notepad_header(self)
        note_layout.addWidget(header_widget)
        ui_qt.separator_cbt(note_layout)

        content_container = ui_qt.widget_cbt(parent=note_layout)
        hor_layout = ui_qt.layout_cbt('h', 8, 4, 8, 8, 0, wid_parent=content_container)
        
        content_layout = ui_qt.layout_cbt('v', parent=hor_layout)

        note_wid = ui_qt.note_pad_cbt(content_layout)
        note_wid.keyPressEvent = lambda event: action.notepad_calc(self, event, note_wid, type_e='press')
        note_wid.keyReleaseEvent = lambda event: action.notepad_calc(self, event, note_wid, type_e='release')
        note_wid.mouseDoubleClickEvent = lambda event: action.notepad_double_click(self, event, note_wid)
        note_wid.contextMenuEvent = lambda event: action.notepad_contextmenu(self, event, note_wid)
        self.note_cbt_wid = note_wid

        if self.notepad_pos[0] > 25 and self.notepad_pos[1] > 25:
            notepad_wid.move(*self.notepad_pos)
        if self.notepad_text:
            note_wid.setPlainText(self.notepad_text)
        self.notepad_cbt.show()
    #endregion

#-------------# fake panel #-------------#
    #region fake panel
    def _fake_panel_(self, mode='default', act_type=None):
        # MAYA inFocus WAR (viewport lost focus in 25-45 ms)
        last_fp_time = time.perf_counter()
        self._agent_47_ = True
    #region Fake event
        def enter(event):
            if not self.popup_show and not is_scrubbing:
                temp_time = time.perf_counter() - last_fp_time
                #print(f'mode: {mode}| enter: {temp_time}') #(for test)
                if temp_time > 0.5:
                    QtCore.QTimer.singleShot(0, self.fp_safe_close)
                    return
                
            if act_type == 'popup':
                self.popup_show = False
                for popup in ('_cbt_popUp_m_LMB_','_cbt_popUp_m_RMB_'):
                    if cmds.popupMenu(popup, exists=True):
                        cmds.deleteUI(popup)

                popup_parent = cmds.control('_fake_panel_wid_', fullPathName=True, query=True)
                if not popup_parent:
                    return
                
                ui_build.marking_menu_LMB(self, popup_parent)

                cntx = core.cntx_check(self)
                ui_build.marking_menu_RMB(self, popup_parent, cntx)

            elif act_type in ('translate', 'rotate'):
                if self.var_target_jnt:
                    if cmds.objExists(self.var_target_jnt):
                        if self.cbt_gizmo:
                            core.gizmo(self, self.var_target_jnt, mode=act_type, )
                    else:
                        with db.CrazyBox_No_Undo():
                            action.clear_slot(self, self.var_target_index)

        def leave(event):
            if not is_scrubbing and (key_release or not self.popup_show):
                QtCore.QTimer.singleShot(25, self.fp_safe_close)

        def close(event):
            if fake_panel:
                self.fake_panel_wid = None
            core.gizmo_soft_kill(self)
            self.active_fp_key = None
            self.popup_show = False
            QtCore.QTimer.singleShot(10, action.cbt_mm_close)
            event.accept()

        def mouse_press(event):
            nonlocal is_scrubbing
            event.accept()


            if act_type not in ('translate', 'rotate') or not self.var_target_jnt:
                is_scrubbing = False
                return
            
            if not cmds.objExists(self.var_target_jnt):
                action.clear_slot(self, self.var_target_index)
                return

            if self.press_LMB or self.press_RMB or self.press_MMB:
                return

            event_button = event.button()

            if event_button == QtCore.Qt.MouseButton.LeftButton:
                tmp_axis = getattr(self, f'{act_type}_LB', None)
                if not tmp_axis:
                    return
                self.press_LMB = True

            elif event_button == QtCore.Qt.MouseButton.RightButton:
                tmp_axis = getattr(self, f'{act_type}_RB', None)
                if not tmp_axis:
                    return
                self.press_RMB = True

            elif event_button == QtCore.Qt.MouseButton.MiddleButton:
                tmp_axis = getattr(self, f'{act_type}_MB', None)
                if not tmp_axis:
                    return
                self.press_MMB = True
            else:
                return
            
            attr_path = f'{self.var_target_jnt}.{act_type}{tmp_axis}'
            if not cmds.objExists(attr_path) or not cmds.getAttr(attr_path, settable=True):
                return
            
            is_scrubbing = True
            self.active_fp_axis = tmp_axis
            core.gizmo_show(self, transform=act_type, axis=tmp_axis)
            core.implicit_press(self, event, trs=act_type, axis=tmp_axis, scrubber=fake_panel)

        def mouse_release(event):
            nonlocal is_scrubbing
            event.accept()
            if act_type not in ('translate', 'rotate'):
                return

            event_button = event.button()
            if event_button == QtCore.Qt.MouseButton.LeftButton and self.press_LMB:
                self.press_LMB = False
            elif event_button == QtCore.Qt.MouseButton.RightButton and self.press_RMB:
                self.press_RMB = False
            elif event_button == QtCore.Qt.MouseButton.MiddleButton and self.press_MMB:
                self.press_MMB = False
            else:
                return

            if is_scrubbing:
                is_scrubbing = False
                axis = self.active_fp_axis
                self.active_fp_axis = None
                core.gizmo_show(self, transform=act_type, axis=axis, state=False)
                core.implicit_release(self, event, act_type, axis, fake_panel)
            if key_release:
                fake_panel.close()

        def mouse_move(event):
            event.accept()
            if act_type not in ('translate', 'rotate'):
                return
            if self.active_fp_axis and is_scrubbing:
                core.implicit_move(self, event, act_type, self.active_fp_axis, fake_panel)

        def keyboard_press(event):
            nonlocal key_release
            event.accept()
            if event.isAutoRepeat():
                return
            if event.key() != self.active_fp_key:
                return
            key_release = False

        def keyboard_release(event):
            nonlocal key_release
            event.accept()
            if event.isAutoRepeat():
                return

            if event.key() != self.active_fp_key:
                return

            key_release = True
            if not self.popup_show and not is_scrubbing:
                fake_panel.close()
    #endregion

        #region init fake panel
        if self.fake_panel_wid:
            try:
                self.fake_panel_wid.close()
            except RuntimeError:
                pass
            self.fake_panel_wid = None

        target_panel = None
        key_release = False
        is_scrubbing = False

        if mode =='default':
            if self._active_viewport_wid_:
                target_panel = self._active_viewport_wid_
                QtCore.QTimer.singleShot(0, lambda: action.event_hotkey_msg(self, act_type))
        elif mode == 'sub':
            target_panel = self.sub_cbt_win
        if target_panel is None:
            return
        
        try:
            fp_qpoint = target_panel.mapToGlobal(QtCore.QPoint(0, 0))
            local_geo = target_panel.geometry()
        except RuntimeError:
            return
        #endregion

        parent_maya = maya_main_win()
        fake_panel = QtWidgets.QWidget(parent=parent_maya)
        fake_panel.setObjectName('_cbt_fake_panel_')
        fake_panel.setWindowFlags(QtCore.Qt.WindowType.Window | QtCore.Qt.WindowType.FramelessWindowHint)
        fake_panel.setAttribute(QtCore.Qt.WA_TranslucentBackground, True)
        fake_panel.setAttribute(QtCore.Qt.WA_DeleteOnClose, True)

        #region Fake Panel init events
        fake_panel.mousePressEvent = mouse_press
        fake_panel.mouseMoveEvent = mouse_move
        fake_panel.mouseReleaseEvent = mouse_release
        
        fake_panel.keyPressEvent = keyboard_press
        fake_panel.keyReleaseEvent = keyboard_release

        fake_panel.enterEvent = enter
        fake_panel.leaveEvent = leave
        fake_panel.closeEvent = close
        #endregion

        fake_panel.setGeometry(fp_qpoint.x(), fp_qpoint.y(), local_geo.width(), local_geo.height())
        self.fake_panel_wid = fake_panel
        
        if self.debug_border:
            fake_panel.setStyleSheet(f'''
                QWidget#_fake_panel_wid_ {{
                    background-color: rgba(0, 0, 0, 2);
                    border: 1px solid #FE8255
                }}
            ''')
        else:
            fake_panel.setStyleSheet(f'''
                QWidget#_fake_panel_wid_ {{
                    background-color: rgba(0, 0, 0, 2);
                }}
            ''')

        main_layout = ui_qt.layout_cbt('v', 0, 0, 0, 0, 0, wid_parent=fake_panel)
        ui_qt.widget_cbt(objName='_fake_panel_wid_', parent=main_layout)

        fake_panel.show()
        fake_panel.activateWindow()
        fake_panel.setFocus()
        
    def fp_safe_close(self):
        if self.fake_panel_wid:
            try:
                self.fake_panel_wid.close()
            except RuntimeError:
                pass
    #endregion
#----------------------------#

    #region UI clear/refresh
    def f_check_db(self):
        if not db.mobj_db_check(self):
            #if not Alive
            if db.start_db(self):
                self.f_ui_clear()
                return False
            return True
        return True

    def f_ui_clear(self):
        tmp_index = self.var_target_index
        self.var_target_jnt = ''
        self.var_target_index = -1
        self.var_startPose = {}
        self.var_root_jnt = ''
        self.var_cached_root = ''
        self.flag_hierarchy = False
        core.reset_sp_axis(self, 'all','all')
        core.setText(self, 'header', '')
        core.setText(self, 'hi', '')
        core.update_ui_btn(self, 'hi', False)
        if self.var_target_index != -1:
            core.update_ui_btn(self, 'act', False, tmp_index)


        for index in range(self.var_sizeArrBtn):
            self.var_slots_jnt[index] = ''
            core.update_ui_btn(self, 'slot', enable=False, index=index)
            core.setText(self, 'slot', 'clear', index)

    def f_ui_refresh(self):       
        if not self.f_check_db(): return

        #slots
        for index in range(self.var_sizeArrBtn):
            attr_path = f'slot{index}'
            tmp_jnt = db.m_get(self, attr_path, 'string', False)

            if tmp_jnt and not cmds.objExists(tmp_jnt):
                tmp_jnt = ''
                db.m_set(self, attr_path, '', 'string', False)
                for trs in ('translate', 'rotate', 'scale'):
                    def_val = 1.0 if trs == 'scale' else 0.0
                    for axis in ('X', 'Y', 'Z'):
                        attr_path = f'slot{index}_{trs}{axis}'
                        db.m_set(self, attr_path, def_val, 'float', False)

            if tmp_jnt != self.var_slots_jnt[index]:
                if tmp_jnt:
                    flag = True
                    self.var_slots_jnt[index] = tmp_jnt
                else:
                    flag = False
                    self.var_slots_jnt[index] = ''
                    tmp_jnt = 'clear'
                core.update_ui_btn(self, 'slot', enable=flag, index=index)
                core.setText(self, 'slot', tmp_jnt, index)

        #target 
        attr_path = 'target_index'
        need_refresh = False
        tmp_index = db.m_get(self, attr_path, db_type='int', check=False)

        if tmp_index != -1:
            if tmp_index != self.var_target_index:
                if self.var_slots_jnt[tmp_index]:
                    need_refresh = True
                    self.var_target_jnt = self.var_slots_jnt[tmp_index]
                    flag = True
                    old_index = self.var_target_index
                    self.var_target_index = tmp_index
                    for trs in ('translate', 'rotate', 'scale'):
                        self.var_startPose[trs] = {}
                        for axis in ('X', 'Y', 'Z'):
                            self.var_startPose[trs][axis] = db.m_get(self, f'slot{tmp_index}_{trs}{axis}', db_type='float', check=False)
                elif self.var_target_index != -1:
                    tmp_index = -1
        
        if tmp_index == -1 and self.var_target_index != -1:
            need_refresh = True
            flag = False
            old_index = None
            tmp_index = self.var_target_index
            self.var_target_jnt = ''
            self.var_target_index = -1
            self.var_startPose = {}

        if need_refresh:
            core.setText(self, 'header', self.var_target_jnt)
            core.update_ui_btn(self, 'act', flag, tmp_index, old_index)

        if self.var_target_jnt:
            for tmp_trs in ('translate', 'rotate', 'scale'):
                for tmp_axis in ('X', 'Y', 'Z'):
                    value = cmds.getAttr(f'{self.var_target_jnt}.{tmp_trs}{tmp_axis}')
                    core.reset_sp_axis(self, tmp_trs, tmp_axis, value, False)
        else:
            core.reset_sp_axis(self, 'all','all')

        #hierarchy button
        with db.CrazyBox_No_Undo():
            tmp_root = db.m_get(self, 'root_jnt', 'string', False)
            tmp_clear_state = False

            if tmp_root and cmds.objExists(tmp_root):
                if tmp_root != self.var_root_jnt:
                    self.var_root_jnt = tmp_root
                    self.var_cached_root = tmp_root
                    tmp_clear_state = True

                if not tmp_clear_state:
                    root_hidden = (cmds.getAttr(f'{tmp_root}.drawStyle') != 0)
                    tmp_clear_state = (self.flag_hierarchy != root_hidden)
                    self.flag_hierarchy = root_hidden

                if tmp_clear_state:
                    action.hierarchy_toggle(self, state=False)
                    core.setText(self, 'hi', tmp_root)

            elif self.var_root_jnt or self.var_cached_root:
                action.hierarchy_toggle(self, state=False)
                self.var_cached_root = ''
                self.var_root_jnt = ''
                core.setText(self, 'hi', '')
    #endregion

    def f_marking_menu(self, state):
        if state == 'popup':
            self.popup_show = False
            action.cbt_mm_close()

            popup_parent = cmds.control('_fake_panel_wid_', fullPathName=True, query=True)
            if not popup_parent:
                return
            
            ui_build.marking_menu_LMB(self, popup_parent)

            cntx = core.cntx_check(self)
            ui_build.marking_menu_RMB(self, popup_parent, cntx)

        elif state == 'close':
            action.cbt_mm_close()

    def f_check_model_panel(self):
        for wid in QtWidgets.QApplication.topLevelWidgets():
            if wid.objectName() == 'markingMenuWindow' and wid.isVisible():
                return
        global_pos = QtGui.QCursor.pos()
        widget = QtWidgets.QApplication.widgetAt(global_pos)

        if not widget:
            self._local_widget_ = None
            return False
        try:
            local_pos = widget.mapFromGlobal(global_pos)
            screen_x = local_pos.x()
            screen_y = widget.height() - local_pos.y() - 1
            self._local_pos_ = [screen_x, screen_y]
            for idx in range(5):
                if not widget:
                    break
                if self.model_panel_name == widget.objectName():
                    widget = None
                    return True
                widget = widget.parent()
        except RuntimeError as error: 
            print(f'[CrazyBox #cbt-007]: {error}')
        self._local_widget_ = None
        widget = None
        return False

    def f_kill_wid(self, widlist):
        all_widgets = QtWidgets.QApplication.topLevelWidgets()
        for widget in all_widgets:
            try:
                for widName in widlist:
                    if widName in widget.objectName():
                        widget.close()
                        widget.deleteLater()
            except RuntimeError as error: 
                print(f'[CrazyBox #cbt-008]: {error}')
        all_widgets = None

    #region eventFilter/show/hide
    def eventFilter(self, watched, event):
        event_type = event.type()
        if event_type not in (QtCore.QEvent.Type.KeyPress, QtCore.QEvent.Type.KeyRelease,):
            return False
        if event.isAutoRepeat():
            return False
        event_key = event.key()
        if event.modifiers() & (QtCore.Qt.KeyboardModifier.ControlModifier |
                        QtCore.Qt.KeyboardModifier.AltModifier |
                        QtCore.Qt.KeyboardModifier.ShiftModifier):
            return False
        
        if self.popUp_chk and event_key == self.key_popUp_key:
            
            if self.f_check_model_panel():               
                if event_type == QtCore.QEvent.Type.KeyPress:
                    self.tmp_return = True                         
                    if self.popUp_cntx and self.popUp_cntx_t in self.current_maya_context:
                        self.tmp_return = False
                    else:
                        self.tmp_return = True
                        self.active_fp_key = event_key
                        self._fake_panel_(act_type='popup')
                    return self.tmp_return

                #if event_type == QtCore.QEvent.Type.KeyRelease:
                    #self.f_marking_menu(state='close')
                    #return False
                
        elif self.focus_chk and event_key == self.key_focus_key:
            if self.f_check_model_panel():
                if event_type == QtCore.QEvent.Type.KeyPress:
                    if self.focus_cntx and self.focus_cntx_t in self.current_maya_context:
                        self.tmp_return = False
                    else:
                        action.fit_view(self, impact=True)
                    return self.tmp_return
                
                if event_type == QtCore.QEvent.Type.KeyRelease:
                    return self.tmp_return
                    
        elif self.translate_chk and event_key == self.key_translate_key:
            if self.f_check_model_panel():
                if event_type == QtCore.QEvent.Type.KeyPress:
                    if self.translate_cntx and self.translate_cntx_t in self.current_maya_context:
                        self.tmp_return = False
                    else:
                        self.tmp_return = True
                        self.active_fp_key = event_key
                        self._fake_panel_(act_type='translate')
                    return self.tmp_return
                
                #if event_type == QtCore.QEvent.Type.KeyRelease:
                    #self.tmp_return = False
                    #return False

        elif self.rotate_chk and event_key == self.key_rotate_key:
            if self.f_check_model_panel():                
                if event_type == QtCore.QEvent.Type.KeyPress:
                    if self.rotate_cntx and self.rotate_cntx_t in self.current_maya_context:
                        self.tmp_return = False
                    else:
                        self.tmp_return = True
                        self.active_fp_key = event_key
                        self._fake_panel_(act_type='rotate')
                    return self.tmp_return
                
                #if event_type == QtCore.QEvent.Type.KeyRelease:
                    #self.tmp_return = False
                    #return False
                    
        return False

    def dockCloseEventTriggered(self):
        db.settings(self, 'save')

        self.f_kill_wid((db.obj_sub_name, '_cbt_fake_panel_', '_crazybox_notepad_'))
        self.f_agent_47_cleanup()
        self.f_script_job('end')
        self.switch_timer.stop()
        self.undo_redo_timer.stop()

        app = QtWidgets.QApplication.instance()
        if app:
            signals_map = (
                (app.focusChanged, '_crazybox_focus_handler_'),
                (app.applicationStateChanged, '_crazybox_spy_state_MAYA_'),
            )
            for signal, attr_name in signals_map:
                handler = getattr(app, attr_name, None)
                if handler:
                    try:
                        signal.disconnect(handler)
                    except (RuntimeError, TypeError):
                        pass
                    finally:
                        setattr(app, attr_name, None)

        try:
            super().dockCloseEventTriggered()
        finally:
            #action.main_app = None
            pass

        if globals().get('crazyBox_tools_hlpr') is self:
            globals()['crazyBox_tools_hlpr'] = None
    def showEvent(self, event):
        super().showEvent(event)

    def hideEvent(self, event):
        try:
            db.settings(self, 'save')
        except RuntimeError as error: 
            print(f'[CrazyBox #cbt-009]: {error}')
            
        super().hideEvent(event)
    #endregion

    #region Script Job
    def f_script_job(self, status):
        if status == 'start':
            self.f_script_job('end')

            control_name = f'{db.obj_main_name}WorkspaceControl'
            parent_ui = control_name if cmds.workspaceControl(control_name, exists=True) else db.obj_main_name

            self._context_jb_index = cmds.scriptJob(
                event=['ToolChanged', self._jb_script_cbt_tool_changed_],
                parent=parent_ui
            )
            self._undo_jb_index = cmds.scriptJob(
                event=['Undo', self._jb_script_cbt_undo_],
                parent=parent_ui
            )
            self._redo_jb_index = cmds.scriptJob(
                event=['Redo', self._jb_script_cbt_redo_],
                parent=parent_ui
            )
            self._new_scene_jb_index = cmds.scriptJob(
                event=['NewSceneOpened', self._jb_script_cbt_scene_changed_],
                parent=parent_ui
            )
            self._open_scene_jb_index = cmds.scriptJob(
                event=['SceneOpened', self._jb_script_cbt_scene_changed_],
                parent=parent_ui
            )

        elif status == 'end':
            job_ids = (
                self._context_jb_index,
                self._undo_jb_index,
                self._redo_jb_index,
                self._new_scene_jb_index,
                self._open_scene_jb_index
            )
            for job_id in job_ids:
                if job_id and cmds.scriptJob(exists=job_id):
                    try:
                        cmds.scriptJob(kill=job_id, force=True)
                    except RuntimeError as error:
                        print(f'[CrazyBox #cbt-010]: {error}')

            self._context_jb_index = None
            self._undo_jb_index = None
            self._redo_jb_index = None
            self._new_scene_jb_index = None
            self._open_scene_jb_index = None

            target_names = (
                '_jb_script_cbt_tool_changed_',
                '_jb_script_cbt_undo_',
                '_jb_script_cbt_redo_',
                '_jb_script_cbt_scene_changed_'
            )
            all_jobs = cmds.scriptJob(listJobs=True) or []
            for job_str in all_jobs:
                if any(name in job_str for name in target_names):
                    try:
                        job_id = int(job_str.split(':')[0])
                        cmds.scriptJob(kill=job_id, force=True)
                    except Exception as error:
                        print(f'[CrazyBox #cbt-011]: {error}')

    def _jb_script_cbt_tool_changed_(self):
        self.current_maya_context = cmds.currentCtx()


    def _jb_script_cbt_undo_(self):
        last_action = cmds.undoInfo(query=True, redoName=True) or ''
        if '[CrazyBox]:' not in last_action and 'action.cbt_marking_menu' not in last_action:
            return
        self.undo_redo_timer.start()

    def _jb_script_cbt_redo_(self):
        last_action = cmds.undoInfo(query=True, undoName=True) or ''
        if '[CrazyBox]:' not in last_action and 'action.cbt_marking_menu' not in last_action:
            return
        self.undo_redo_timer.start()

    def _jb_script_cbt_scene_changed_(self):
        def timer_refresh():
            self._restart_ = False

            if not db.check_db(self):
                tmp_txt = 'clear'
                self.f_ui_clear()
            else:
                tmp_txt = 'refresh'
                self.f_ui_refresh()

            print(f'[CrazyBox]: {tmp_txt} UI')

        if not self._restart_:
            self._restart_ = True
            QtCore.QTimer.singleShot(75, timer_refresh)
    #endregion

#region show crazy box
def cleanUp_ui():
    global crazyBox_tools_hlpr
    base_name = db.obj_main_name
    control_name = f'{db.obj_main_name}WorkspaceControl'
    try:
        if 'crazyBox_tools_hlpr' in globals() and crazyBox_tools_hlpr:
            crazyBox_tools_hlpr.close()
            #crazyBox_tools_hlpr.deleteLater()
    except Exception as error: 
        print(f'[CrazyBox #cbt-012]: {error}')
    finally:
        crazyBox_tools_hlpr = None
    try:
        if cmds.workspaceControl(control_name, exists=True):
            cmds.workspaceControl(control_name, edit=True, close=True)
            cmds.deleteUI(control_name, control=True)
    except RuntimeError as error: 
        print(f'[CrazyBox #cbt-013]: {error}')

    all_widgets = QtWidgets.QApplication.topLevelWidgets()
    for widget in all_widgets:
        try:
            if base_name in widget.objectName():
                widget.close()
                widget.deleteLater()
        except RuntimeError as error: 
            print(f'[CrazyBox #cbt-014]: {error}')
    all_widgets = None
    cmds.evalDeferred(show_crazy_box_ui)
    
def show_crazy_box_ui():
    def move_cbt():
        main_win = maya_main_win()
        maya_geo = main_win.frameGeometry()
        cbt_geo = cbt_win.frameGeometry()
        cbt_geo.moveCenter(maya_geo.center())
        cbt_win.move(cbt_geo.topLeft())

    global crazyBox_tools_hlpr
    global crazy_box_tools_first_show

    crazyBox_tools_hlpr = CrazyBoxTools()
    crazyBox_tools_hlpr.show(
        dockable=True, 
        retain=False,
        width=300, 
        height=400,
    )
    if 'crazy_box_tools_first_show' not in globals():
        crazy_box_tools_first_show = True
        cbt_win = crazyBox_tools_hlpr.window()
        if cbt_win and cbt_win.objectName() != 'MayaWindow':
            QtCore.QTimer.singleShot(10, move_cbt)

if __name__ == '__main__':
    cleanUp_ui()

#endregion