# ==============================================================================
# CrazyBox Tools (v0.01) for Autodesk Maya
# Copyright (c) 2026 [Garpich]. All rights reserved.
#
# License: Free for personal, educational, and studio production use.
#          Selling or redistributing this tool (or derivatives) for profit
#          is strictly prohibited. See LICENSE file for full terms.
# Official Repository: https://github.com/Garpich/CrazyBox
# ==============================================================================
import cbt_qt_element as ui_qt

sf = ui_qt._dpi_sf_
px_1 = round(1 * sf + 0.01)
px_2 = round(2 * sf + 0.01)
px_3 = round(3 * sf + 0.01)
px_4 = round(4 * sf + 0.01)
px_5 = round(5 * sf + 0.01)
px_6 = round(6 * sf + 0.01)
px_8 = round(8 * sf + 0.01)
px_10 = round(10 * sf + 0.01)
px_12 = round(12 * sf + 0.01)
px_13 = round(13 * sf + 0.01)
px_14 = round(14 * sf + 0.01)
if px_14 == 21: px_14 = 20

px_15 = round(15 * sf + 0.01)
px_20 = round(20 * sf + 0.01)
px_21 = round(21 * sf + 0.01)
px_22 = round(22 * sf + 0.01)
px_23 = round(23 * sf + 0.01)
px_25 = round(25 * sf + 0.01)

qss = f'''
/* ----------- base ----------- */
    QWidget {{
        font-family: 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
        font-size: {px_12}px;
    }}
    QMainWindow, QDialog {{
        background-color: #444444;
    }}
    QMainWindow > QWidget {{
        background-color: #444444;
    }}
    QToolButton {{ background: transparent; border: 0; }}
    QToolButton:pressed {{ padding-top: {px_2}px; }}
    QTextEdit {{
        background-color: #2B2B2B;
        color: #BDBDBD;
        border: {px_1}px solid #333333;
        border-radius: {px_3}px;
        font-family: 'Consolas', 'Courier New', monospace; 
        font-size: {px_13}px;
    }}
    QWidget#subBody {{
        background-color: #444444;
        border: {px_1}px solid #2B2B2B;
        border-radius: {px_6}px;
    }}

/* ----------- QMenu ----------- */
    QMenu {{
        background-color: #444444;
        border: {px_2}px solid #2B2B2B;
        padding: {px_4}px;
        border-radius: {px_3}px;
    }}
    QMenu::item {{
        padding: {px_5}px {px_10}px {px_5}px {px_10}px;
        color: #BDBDBD;
        font-family: 'Segoe UI', Arial;
        font-size: {px_12}px;
        border: {px_2}px solid #444444;
    }}
    QMenu::item:selected {{ 
        border-radius: {px_4}px;
        background-color: #545454; 
        color: #FFFFFF;
        border: {px_2}px solid #737373;
    }}
    QMenu::item:disabled {{
        color: #696969;
    }}
    QMenu::separator {{
        height: {px_1}px;
        border-top: {px_1}px solid #1A1A1A;
        background: #616161;
        margin: {px_4}px 0px;
    }}

/* ----------- LABEL ----------- */

    QLabel {{
        font-size: {px_12}px;
        padding-bottom: {px_2}px;
        color: #BDBDBD;
    }}

    QLabel#mouse_btn_label {{
        font-size: {px_12}px;
        color: #808080;
    }}

    QLabel#trs_label {{
        font-size: {px_13}px;
        font-weight: bold;
        padding-bottom: {px_2}px;
    }}

    QLabel#mid_bold_label {{
        font-size: {px_12}px;
        font-weight: bold;
        color: #808080;
    }}

    QLabel#Header {{
        font-size: {px_14}px;
        padding-bottom: {px_2}px;
        font-weight: bold;
        color: #BDBDBD;
    }}
    QLabel:disabled {{
        color: #696969;
    }}

/* ----------- LINE EDITE ----------- */    
    QLineEdit {{
        font-size: {px_13}px;
        background-color: #2B2B2B;
        color: #BDBDBD;
        border-top: {px_1}px solid #1A1A1A;
        border-left: {px_1}px solid #333333;
        border-right: {px_1}px solid #4C4C4C;
        border-bottom: {px_1}px solid #4C4C4C;
        border-radius: {px_3}px;
        padding-bottom: {px_2}px;
    }}
    QLineEdit#hotkey {{
        /*margin-top: {px_2}px;*/
        padding-bottom: {px_2}px;
        padding-top: -{px_2}px;
    }}
    QLineEdit:disabled {{
        background-color: #383838;
        color: #696969;
        border: {px_2}px solid #4C4C4C;
        border-radius: {px_3}px;
        padding-bottom: {px_2}px;
    }}
/* ----------- CHECK BOX ----------- */
    QCheckBox#chk_xyz {{
        font-weight: bold;
        color: #808080;
    }}
    QCheckBox {{
        font-size: {px_12}px;
        border-radius: {px_1}px;
        padding-bottom: {px_2}px;
        color: #BDBDBD; 
        spacing: {px_4}px;
    }}
    QCheckBox::indicator {{
        width: {px_14}px;
        height: {px_14}px;
        margin-top: {px_2}px;
        subcontrol-position: left center;
        background-color: #2B2B2B;
        border: {px_1}px solid #3A3A3A;
        border-radius: {px_3}px;
    }}
    QCheckBox::indicator:hover {{
        border: {px_2}px solid #925A45;
        width: {px_12}px;
        height: {px_12}px;
    }}
    QCheckBox::indicator:checked {{
        image: url(:/expand_icon);  /* collapse_icon expand_icon*/
        width: {px_14}px;
        height: {px_14}px;
    }}

    QCheckBox::indicator:checked:hover {{
        width: {px_12}px;
        height: {px_12}px;
        border: {px_2}px solid #925A45;
    }}
    QCheckBox:disabled {{
        color: #696969; 
    }}
    QCheckBox::indicator:disabled {{
        width: {px_12}px;
        height: {px_12}px;
        background-color: #383838;
        border: {px_2}px solid #4C4C4C;
    }}
/* ----------- SLIDER ----------- */
    QSlider:horizontal {{
        height: {px_25}px;
    }}
    QSlider::groove:horizontal {{
        border-top: {px_1}px solid #1A1A1A;
        height: {px_3}px; 
        background: #2B2B2B;
        border-radius: {px_2}px;
    }}
    QSlider::handle:horizontal {{
        background-color: qlineargradient(
            x1:0, y1:0, x2:0, y2:1,
            stop:0 #797979, 
            stop:1 #656565
            );
        border-top: {px_1}px solid #858585;
        border-bottom: {px_1}px solid #1A1A1A;
        border-left: {px_1}px solid #525252;
        border-right: {px_1}px solid #2B2B2B;
        width: {px_8}px;
        height: {px_8}px;
        margin: {-px_8}px 0;
        border-radius: {px_2}px;
    }}
    QSlider::handle:horizontal:hover {{
        background-color: #A0A0A0;
    }}
    QSlider::handle:horizontal:pressed {{
        background-color: #A0A0A0;
    }}
/* ----------- TAB ----------- */
    QTabWidget > QWidget {{
        background-color: #444444;
    }}
    QTabWidget::pane {{
        border: {px_1}px solid #2B2B2B;
        top: {-px_1}px; 
        background-color: #444444; 
    }}
    QTabBar::tab {{
        font-size: {px_12}px;
        padding: {px_2}px {px_10}px;
        color: #BDBDBD;
        background-color: #373737;
        border: {px_1}px solid #2B2B2B;
        border-bottom: 0; 
        border-top-left-radius: {px_3}px;
        border-top-right-radius: {px_3}px;
        margin-right: {px_2}px;
    }}
    QTabBar::tab:selected {{
        background-color: #444444; 
        color: #FFFFFF;
        border-bottom: {px_1}px solid #444444; 
    }}
    QTabBar::tab:hover:!selected {{
        background-color: #404040;
        color: #FFFFFF;
    }}

/* ---------- BUTTON ---------- */
    QPushButton {{
        background-color: #4D4D4D;
        color: #BFBFBF;
        font-size: {px_13}px;
        text-align: center;
        padding-bottom: {px_2}px;
        border: {px_2}px solid #5A5A5A;
        border-radius: {px_4}px;
    }}
    QPushButton:hover {{
        background-color: #545454;
        color: #FFFFFF;
        border: {px_2}px solid #737373;
    }}
    QPushButton:pressed {{
        background-color: #404040;
        color: #808080;    
        border: {px_2}px solid #4C4C4C;
        padding-top: {px_2}px;
    }}
    QPushButton:disabled {{
        background-color: #464646;
        color: #696969;
        border: {px_2}px solid #4C4C4C;
    }}
/* ----------- button clear_btn ----------- */
    QPushButton#clear_btn {{
        font-size: {px_14}px;
    }}
    QPushButton#clear_btn:hover {{
        background-color: #4D3434; 
        border: {px_2}px solid #E9595C;
    }}
    QPushButton#clear_btn:pressed {{
        background-color: #4D4040;
        border: {px_2}px solid #804041;
    }}
    QPushButton#clear_btn:disabled {{
        background-color: #464646;
        color: #696969;
        border: {px_2}px solid #4C4C4C;
    }}
    /* -------------- reset_btn -------------- */
    QPushButton#reset_btn {{
        font-size: {px_20}px;
        padding-bottom: {px_1}px;
    }}
    QPushButton#reset_btn:hover {{
        background-color: #3B334C;
        color: #AE9DD9;
        border: {px_2}px solid #AE9DD9;
    }}
    QPushButton#reset_btn:pressed {{
        background-color: #3C3845;
        color: #808080;
        border: {px_2}px solid #564180;
    }}
    QPushButton#reset_btn:disabled {{
        background-color: #464646;
        color: #696969;
        border: {px_2}px solid #4C4C4C;
    }}
    /* -------------- save_btn -------------- */
    QPushButton#save_btn {{
        font-size: {px_20}px;
        padding-bottom: {px_1}px;
    }}
    QPushButton#save_btn:hover {{
        background-color: #634D46;
        border: {px_2}px solid #FE8255;
    }}
    QPushButton#save_btn:pressed {{
        background-color: #4C403C;
        border: {px_2}px solid #734837;
    }}

    /* ----------- reset_trs ----------- */
    QPushButton#reset_trs:hover {{
        border: {px_2}px solid #B29CDE;
    }}
    QPushButton#reset_trs:pressed {{       
        border: {px_2}px solid #4C4C4C;
    }}
/* ----------- slot_btn 'full'----------- CC8283 */
    QPushButton#slot_btn[state='full'] {{
        background-color: #4D4D4D;
        border: {px_2}px solid #5A5A5A;
    }}
    QPushButton#slot_btn[state='full']:hover {{
        background-color: #545454; 
        border: {px_2}px solid #737373;
    }}
    QPushButton#slot_btn[state='full']:pressed {{
        background-color: #404040;
        border: {px_2}px solid #4C4C4C;         
    }}
/* ------ slot btn 'active' ------ */
    QPushButton#slot_btn[state='active'] {{
        background-color: #5C4F4B;
        border: {px_2}px solid #9D5E46;
    }}
    QPushButton#slot_btn[state='active']:hover {{
        background-color: #634D46; 
        border: {px_2}px solid #FE8255;
    }}
    QPushButton#slot_btn[state='active']:pressed {{
        background-color: #4C403C;
        border: {px_2}px solid #734837;          
    }}
    /* ------ slot btn 'clear' ------ */
    QPushButton#slot_btn[state='clear'] {{
        background-color: #444444;
        border: {px_2}px solid #4F4F4F;
    }}
    QPushButton#slot_btn[state='clear']:hover {{
        background-color: #4A4A4A; 
        border: {px_2}px solid #545454;
    }}

/* ----------- slot hide panel ----------- */
    QPushButton#slotHide {{
        background-color: transparent; 
        color: #BDBDBD;
        font-weight: bold;
        border: 0;
        border-radius: 0;
    }}
    QPushButton#slotHide:hover {{
        color: #FFFFFF;
    }}
    QPushButton#slotHide:pressed {{
        color: #BDBDBD;
        padding-top: {px_3}px;
    }}
    QPushButton#header_btn{{
        background-color: transparent; 
        font-size: {px_14}px;
        padding-bottom: {px_2}px;
        font-weight: bold;
        color: #BDBDBD;
        border: 0;
        border-radius: 0;
    }}
    QPushButton#header_btn:hover {{
        color: #FFFFFF;
    }}
    QPushButton#header_btn:pressed {{
        color: #BDBDBD;
        padding-top: {px_2}px;
    }}
    QPushButton#hide{{
        background-color: transparent;
        text-align: left;
        color: #808080;
        font-size: {px_13}px;
        border: 0;
        border-radius: 0;
    }}

    QPushButton#hide[align='center']{{text-align: center;}}

    QPushButton#hide:hover{{
        color: #FFFFFF;
    }}
    QPushButton#hide:pressed{{
        color: #BDBDBD;
    }}
/* ----------- sub button ----------- */
    QPushButton#scrubber {{
        background-color: #444444;
        border: {px_2}px solid #4F4F4F;
        font-weight: bold;
        color: #808080;
        font-size: {px_13}px;
        border-radius: {px_4}px;
        padding-bottom: {px_2}px;
    }}
    QPushButton#scrubber:hover {{
        background-color: #4A4A4A; 
        color: #FFFFFF;
        border: {px_2}px solid #545454;
    }}
    QPushButton#scrubber:pressed {{
        background-color: #3D3D3D;
        color: #8C8C8C;
        padding-top: 0px;
        border: {px_2}px solid #4C4C4C;
    }}

'''
