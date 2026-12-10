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
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtGui import QFontMetrics

try:
    _dpi_sf_ = cmds.mayaDpiSetting(query=True, scaleValue=True)
except Exception:
    _dpi_sf_ = 1.0

def geo_cbt(target, width=None, height=None, objName=None):
    if objName is not None: 
        target.setObjectName(objName)

    if width is not None and height is not None:
        width = round((width*_dpi_sf_) + 0.01)
        height = round((height*_dpi_sf_) + 0.01)
        target.setFixedSize(width, height)
    else:
        if width is not None:
            width = round((width*_dpi_sf_) + 0.01)
            target.setFixedWidth(width)
        if height is not None:
            height = round((height*_dpi_sf_) + 0.01)
            target.setFixedHeight(height)

def icon_btn(size, icon_path, parent=None):
    icon_btn = QtWidgets.QToolButton()
    icon_btn.setIcon(QtGui.QIcon(icon_path))
    icon_btn.setIconSize(QtCore.QSize(size, size))
    icon_btn.setFixedSize(size, size)
    icon_btn.setAutoRaise(True)

    if parent is not None:
        parent.addWidget(icon_btn)
    return icon_btn

def button_cbt(name=None, width=None, height=None, objName=None, parent=None):
    button = QtWidgets.QPushButton()
    if name is not None: button.setText(f'{name}')
    geo_cbt(button, width, height, objName)
    if parent is not None:
        parent.addWidget(button)
    return button

def button_hide(name=None, width=0, height=None, objName='hide', separator='', spacing_label=None, spacing_v=None, align=None, parent=None, connect=None):
    def f_hide():
        flag = tmp_wid.isVisible()
        tmp_wid.setVisible(not flag)
        tmp_name = name if name else ('▼ ▼ ▼' if flag else '▲ ▲ ▲')
        new_txt  = f'▼ {tmp_name} ▼' if flag else f'▲ {tmp_name} ▲'
        tmp_btn.setText(new_txt)
        if connect is not None:
            connect()

    tmp_btn = button_cbt(height=height, objName=objName)

    tmp_layout = layout_cbt('v', spacing=spacing_v, align=align, parent=parent)
    #label
    label_layout = layout_cbt('h', spacing=spacing_label, align=align, parent=tmp_layout)
    if separator in ('front', 'all'):
        separator_cbt(label_layout)
    tmp_txt = f'▼ {name} ▼' if name else '▼ ▼ ▼ ▼ ▼'
    
    label_layout.addWidget(tmp_btn)
    font = tmp_btn.font()
    width_int = QFontMetrics(font).horizontalAdvance(tmp_txt)
    tmp_btn.setText(tmp_txt)
    tmp_w = round((width*_dpi_sf_) + 0.01)
    tmp_btn.setFixedWidth(width_int + tmp_w)
    tmp_btn.clicked.connect(f_hide)
    if separator in ('back', 'all'):
        separator_cbt(label_layout)
    #-----------
    tmp_wid = widget_cbt(parent=tmp_layout)
    tmp_wid.setVisible(False)

    return tmp_wid

def chkBox_cbt (name=None, Checked=None, width=None, height=None, objName=None, parent=None):
    chkBox = QtWidgets.QCheckBox()
    geo_cbt(chkBox, width, height, objName)
    if name is not None: chkBox.setText(name)
    if Checked is not None: chkBox.setChecked(Checked)

    if parent is not None:
        parent.addWidget(chkBox)
    return chkBox

def slider_cbt(defVal=None, min=None, max=None, width=None, height=None, objName=None, parent=None):
    slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
    geo_cbt(slider, width, height, objName)
    
    if min is not None: slider.setMinimum(round(min * 100))
    if max is not None: slider.setMaximum(round(max * 100))

    if defVal is not None: slider.setValue(round(defVal * 100))
    else: slider.setValue(0)

    if parent is not None:
        parent.addWidget(slider)
    return slider

def float_cbt(val=None, width=None, height=None, decimal=3, objName=None, parent=None):
    float_edit = QtWidgets.QLineEdit()
    geo_cbt(float_edit, width, height, objName)
    float_edit.setContextMenuPolicy(QtCore.Qt.NoContextMenu)

    reg_exp = QtCore.QRegularExpression(r"^-?\d*[\.,]?\d{0,6}$")
    validator = QtGui.QRegularExpressionValidator(reg_exp, float_edit)
    float_edit.setValidator(validator)
    if val is not None: float_edit.setText(f'{val:.{decimal}f}')

    float_edit.setAlignment(QtCore.Qt.AlignCenter)

    if parent is not None:
        parent.addWidget(float_edit)
    return float_edit

def text_cbt(val=None, width=None, height=None, objName=None, align=None, assign_key=False, symbl=False, placeholder=None, parent=None):
    text_edit = QtWidgets.QLineEdit()
    geo_cbt(text_edit, width, height, objName)
    text_edit.setContextMenuPolicy(QtCore.Qt.NoContextMenu)
    
    if placeholder:
        if val is None: val = '/'
        text_edit.setPlaceholderText(str(val))
    
    if symbl:
        text_edit.setMaxLength(1)
        
    if assign_key:
        regex_str = "^[a-z]*$"
        if symbl:
            regex_str = "^[a-z]?$"
            
        rx = QtCore.QRegularExpression(regex_str)
        validator = QtGui.QRegularExpressionValidator(rx, text_edit)
        text_edit.setValidator(validator)

    if val is not None and not placeholder: 
        text_edit.setText(f'{val}')

    if align == 'left': text_edit.setAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
    elif align == 'right': text_edit.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
    else: text_edit.setAlignment(QtCore.Qt.AlignCenter)

    if parent is not None:
        parent.addWidget(text_edit)
    return text_edit

def label_cbt(text=None, align=None, width=None, height=None, objName=None, parent=None, enable=None):
    label = QtWidgets.QLabel()
    label.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents, True)
    geo_cbt(label, width, height, objName)

    if align == 'center': label.setAlignment(QtCore.Qt.AlignCenter)
    elif align == 'left': label.setAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
    elif align == 'right': label.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
    
    if text is not None:label.setText(text)
    if enable is not None: label.setEnabled(enable)
    if parent is not None:
        parent.addWidget(label)
    return label

def note_pad_cbt(parent=None):
    note_pad = QtWidgets.QTextEdit()
    note_pad.resize(0, 0)
    note_pad.setPlaceholderText("Paste or type text here... (Copy/Paste)")
    note_pad.setSizePolicy(
        QtWidgets.QSizePolicy.Ignored, 
        QtWidgets.QSizePolicy.Ignored
    )
    if parent is not None:
        parent.addWidget(note_pad)
    return note_pad

def spacer_cbt(target_layout=None, width=None, height=None, debug=False):
    spacer = QtWidgets.QFrame()
    geo_cbt(spacer, width, height)

    if debug : 
        color = 'QFrame {background-color: rgba(255, 255, 255, 0.5); }'
    else: color = 'QFrame {background-color: transparent; }'
    spacer.setStyleSheet(color)

    if target_layout is not None: target_layout.addWidget(spacer)
    return spacer

def separator_cbt(parent=None, vertical=False, width=None, height=None):
    line = QtWidgets.QFrame()
    geo_cbt(line, width, height)

    if vertical:
        line.setFrameShape(QtWidgets.QFrame.VLine)
    else:
        line.setFrameShape(QtWidgets.QFrame.HLine)
    line.setFrameShadow(QtWidgets.QFrame.Sunken)

    line.setLineWidth(round((1*_dpi_sf_) + 0.01))
    if parent is not None:
        parent.addWidget(line)
    return line

def widget_cbt(left=0, top=0, right=0, bottom=0, visible=None, minHeight=None, height=None, objName=None, parent=None, wid_parent=None):
    widget = QtWidgets.QWidget(wid_parent) if wid_parent else QtWidgets.QWidget()

    widget.setContentsMargins(round((left*_dpi_sf_) + 0.01), 
                                round((top*_dpi_sf_) + 0.01), 
                                round((right*_dpi_sf_) + 0.01), 
                                round((bottom*_dpi_sf_) + 0.01))
    
    if height is not None: widget.setFixedHeight(round((height*_dpi_sf_) + 0.01))
    if minHeight is not None: widget.setMinimumHeight(round((minHeight*_dpi_sf_) + 0.01))
    if visible is not None: widget.setVisible(visible)
    if objName is not None: widget.setObjectName(objName)

    if parent is not None:
        parent.addWidget(widget)
    return widget

def layout_cbt(type='v', left=0, top=0, right=0, bottom=0, spacing=None, align=None, parent=None, wid_parent=None):
    if type == 'h':
        layout = QtWidgets.QHBoxLayout(wid_parent) if wid_parent else QtWidgets.QHBoxLayout()
    elif type == 'v':
        layout = QtWidgets.QVBoxLayout(wid_parent) if wid_parent else QtWidgets.QVBoxLayout()

    layout.setContentsMargins(round((left*_dpi_sf_) + 0.01), 
                                round((top*_dpi_sf_) + 0.01), 
                                round((right*_dpi_sf_) + 0.01), 
                                round((bottom*_dpi_sf_) + 0.01))

    if align == 'center': layout.setAlignment(QtCore.Qt.AlignCenter)
    elif align == 'left': layout.setAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
    elif align == 'right': layout.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
    elif align =='top': layout.setAlignment(QtCore.Qt.AlignTop)

    if spacing is not None:
        spacing = round((spacing*_dpi_sf_) + 0.01)
        layout.setSpacing(spacing)

    if parent is not None:
        parent.addLayout(layout)
    return layout