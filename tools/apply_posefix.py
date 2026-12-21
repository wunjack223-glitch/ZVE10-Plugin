#!/usr/bin/env python3
"""Patch ZVE10-Plugin touch UI: pose top bar + LUT drawer edge controls."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RUNTIME = ROOT / "include" / "zvp_runtime.h"
POSE = ROOT / "src" / "ui" / "page_pose.c"
LUT = ROOT / "src" / "ui" / "overlay_lut_drawer.c"
INPUT = ROOT / "src" / "zvp_input_hook.c"


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"[posefix] {label}: expected 1 match, found {count}")
    return text.replace(old, new, 1)


def main() -> None:
    rt = RUNTIME.read_text(encoding="utf-8")
    rt = replace_once(
        rt,
        "#define ZVP_POSE_TOP_BAR_Y 0\n#define ZVP_POSE_TOP_BAR_W 640",
        "#define ZVP_POSE_TOP_BAR_Y 8\n#define ZVP_POSE_TOP_BAR_W 640",
        "top bar Y",
    )
    rt = replace_once(
        rt,
        "#define ZVP_POSE_PICKER_Y  50\n#define ZVP_POSE_PICKER_W  600\n#define ZVP_POSE_PICKER_H  328",
        "#define ZVP_POSE_PICKER_Y  58\n#define ZVP_POSE_PICKER_W  600\n#define ZVP_POSE_PICKER_H  320",
        "picker Y/H",
    )
    RUNTIME.write_text(rt, encoding="utf-8")

    pose = POSE.read_text(encoding="utf-8")
    pose = replace_once(
        pose,
        """static lv_obj_t *make_pose_bar_btn(lv_obj_t *parent, int32_t x, int32_t y,
                                   int32_t w, int32_t h, const char *txt,
                                   lv_event_cb_t cb, lv_obj_t **out_lbl)
{
    lv_obj_t *b = lv_button_create(parent);
    lv_obj_set_pos(b, x, y);
    lv_obj_set_size(b, w, h);
    zvp_ui_style_frameless_item(b);
    lv_obj_add_event_cb(b, cb, LV_EVENT_CLICKED, NULL);
    lv_obj_t *l = zvp_ui_make_label(b, txt, &zvp_font_zh18, ZVP_COLOR_WHITE);
    lv_obj_center(l);
    if (out_lbl) *out_lbl = l;
    return b;
}
""",
        """static lv_obj_t *make_pose_bar_btn_ex(lv_obj_t *parent, int32_t x, int32_t y,
                                      int32_t w, int32_t h, const char *txt,
                                      lv_event_cb_t cb, lv_obj_t **out_lbl,
                                      lv_event_code_t trigger)
{
    lv_obj_t *b = lv_button_create(parent);
    lv_obj_set_pos(b, x, y);
    lv_obj_set_size(b, w, h);
    zvp_ui_style_frameless_item(b);
    /* 顶部浮窗栏用 LV_EVENT_PRESSED：按下即响应，避免松手前轻微滑动/抖动被误判为拖动而吃掉点击 */
    lv_obj_add_event_cb(b, cb, trigger, NULL);
    lv_obj_t *l = zvp_ui_make_label(b, txt, &zvp_font_zh18, ZVP_COLOR_WHITE);
    lv_obj_center(l);
    if (out_lbl) *out_lbl = l;
    return b;
}

static lv_obj_t *make_pose_bar_btn(lv_obj_t *parent, int32_t x, int32_t y,
                                   int32_t w, int32_t h, const char *txt,
                                   lv_event_cb_t cb, lv_obj_t **out_lbl)
{
    return make_pose_bar_btn_ex(parent, x, y, w, h, txt, cb, out_lbl, LV_EVENT_CLICKED);
}
""",
        "button helper",
    )
    pose = replace_once(
        pose,
        "    /* 顶部 B1 浮窗栏 (0, 0, 640x46)：< 上姿 | 角度 | 下姿 > | 图库 | 关闭 */\n",
        "    /* 顶部 B1 浮窗栏 (0, 8, 640x46，下移避让屏幕顶边触控死区)：< 上姿 | 角度 | 下姿 > | 图库 | 关闭\n"
        "     * 关闭键加宽到 180px 并内收，所有按键改为按下即触发 */\n",
        "top bar comment",
    )
    pose = replace_once(
        pose,
        """    s_pose.btn_prev = make_pose_bar_btn(s_pose.top_bar, 6, 2, 104, 41,
                                        ZVP_TR("< 上姿", "< Prev", "< Tr", "< 前", "< ก่อน"),
                                        on_pose_prev_clicked, NULL);
    s_pose.btn_angle = make_pose_bar_btn(s_pose.top_bar, 114, 2, 156, 41,
                                         ZVP_TR("正面", "Front", "Trước", "正面", "หน้า"),
                                         on_pose_angle_clicked, &s_pose.lbl_angle);
    s_pose.btn_next = make_pose_bar_btn(s_pose.top_bar, 274, 2, 104, 41,
                                        ZVP_TR("下姿 >", "Next >", "Sau >", "次 >", "ถัดไป >"),
                                        on_pose_next_clicked, NULL);
    s_pose.btn_picker = make_pose_bar_btn(s_pose.top_bar, 382, 2, 144, 41,
                                          ZVP_TR("图库", "Grid", "Kho", "一覧", "คลัง"),
                                          on_pose_picker_toggle_clicked, &s_pose.lbl_picker);
    s_pose.btn_close = make_pose_bar_btn(s_pose.top_bar, 530, 2, 104, 41,
                                         ZVP_TR("关闭", "Close", "Tắt", "閉じる", "ปิด"),
                                         on_pose_close_clicked, &s_pose.lbl_close);
""",
        """    s_pose.btn_prev = make_pose_bar_btn_ex(s_pose.top_bar, 4, 3, 96, 40,
                                           ZVP_TR("< 上姿", "< Prev", "< Tr", "< 前", "< ก่อน"),
                                           on_pose_prev_clicked, NULL, LV_EVENT_PRESSED);
    s_pose.btn_angle = make_pose_bar_btn_ex(s_pose.top_bar, 102, 3, 112, 40,
                                            ZVP_TR("正面", "Front", "Trước", "正面", "หน้า"),
                                            on_pose_angle_clicked, &s_pose.lbl_angle, LV_EVENT_PRESSED);
    s_pose.btn_next = make_pose_bar_btn_ex(s_pose.top_bar, 216, 3, 96, 40,
                                           ZVP_TR("下姿 >", "Next >", "Sau >", "次 >", "ถัดไป >"),
                                           on_pose_next_clicked, NULL, LV_EVENT_PRESSED);
    s_pose.btn_picker = make_pose_bar_btn_ex(s_pose.top_bar, 314, 3, 126, 40,
                                             ZVP_TR("图库", "Grid", "Kho", "一覧", "คลัง"),
                                             on_pose_picker_toggle_clicked, &s_pose.lbl_picker, LV_EVENT_PRESSED);
    s_pose.btn_close = make_pose_bar_btn_ex(s_pose.top_bar, 442, 3, 180, 40,
                                            ZVP_TR("关闭", "Close", "Tắt", "閉じる", "ปิด"),
                                            on_pose_close_clicked, &s_pose.lbl_close, LV_EVENT_PRESSED);
""",
        "top bar buttons",
    )
    POSE.write_text(pose, encoding="utf-8")

    lut = LUT.read_text(encoding="utf-8")
    lut = replace_once(
        lut,
        "    ZVP_DRW_RULER_W        = 300,\n    ZVP_DRW_RULER_CENTER_X = 150,",
        "    ZVP_DRW_RULER_W        = 284,\n    ZVP_DRW_RULER_CENTER_X = 142,",
        "LUT ruler width",
    )
    lut = replace_once(
        lut,
        "    lv_obj_add_event_cb(btn, cb, LV_EVENT_CLICKED, ud);",
        "    /* 顶部分类/品牌键改为按下即触发，避免边缘触控松手判定不稳定 */\n"
        "    lv_obj_add_event_cb(btn, cb, LV_EVENT_PRESSED, ud);",
        "LUT top bar trigger",
    )
    lut = replace_once(
        lut,
        "    lv_obj_set_pos(s_drw.top_bar, 0, 0);\n    lv_obj_set_size(s_drw.top_bar, 108, 56);",
        "    /* 整体离屏幕边缘留 8px，避开面板顶边触控死区 */\n"
        "    lv_obj_set_pos(s_drw.top_bar, 8, 8);\n    lv_obj_set_size(s_drw.top_bar, 108, 56);",
        "LUT top bar pos",
    )
    lut = replace_once(
        lut,
        "    lv_obj_set_pos(s_drw.left_panel, 0, 56);\n    lv_obj_set_size(s_drw.left_panel, 108, 372);",
        "    lv_obj_set_pos(s_drw.left_panel, 8, 64);\n    lv_obj_set_size(s_drw.left_panel, 108, 364);",
        "LUT left panel pos/size",
    )
    lut = replace_once(
        lut,
        "    lv_obj_set_size(s_drw.list, 107, 322);",
        "    lv_obj_set_size(s_drw.list, 107, 314);",
        "LUT list height",
    )
    lut = replace_once(
        lut,
        "        lv_obj_add_event_cb(row, on_row_clicked, LV_EVENT_CLICKED, (void *)(uintptr_t)i);",
        "        lv_obj_add_event_cb(row, on_row_clicked, LV_EVENT_PRESSED, (void *)(uintptr_t)i);",
        "LUT row trigger",
    )
    lut = replace_once(
        lut,
        "    lv_obj_set_pos(s_drw.btn_off, 0, 322);",
        "    lv_obj_set_pos(s_drw.btn_off, 0, 314);",
        "LUT off button y",
    )
    lut = replace_once(
        lut,
        "    lv_obj_add_event_cb(s_drw.btn_off, on_off_clicked, LV_EVENT_CLICKED, NULL);",
        "    lv_obj_add_event_cb(s_drw.btn_off, on_off_clicked, LV_EVENT_PRESSED, NULL);",
        "LUT off trigger",
    )
    lut = replace_once(
        lut,
        "    lv_obj_set_pos(s_drw.btn_fav_float, 540, 338);",
        "    lv_obj_set_pos(s_drw.btn_fav_float, 532, 338);",
        "LUT fav float x",
    )
    lut = replace_once(
        lut,
        "    lv_obj_add_event_cb(s_drw.btn_fav_float, on_fav_float_clicked, LV_EVENT_CLICKED, NULL);",
        "    lv_obj_add_event_cb(s_drw.btn_fav_float, on_fav_float_clicked, LV_EVENT_PRESSED, NULL);",
        "LUT fav float trigger",
    )
    lut = replace_once(
        lut,
        "    lv_obj_set_pos(s_drw.ruler_bar, 108, 338);\n    lv_obj_set_size(s_drw.ruler_bar, 532, 40);",
        "    lv_obj_set_pos(s_drw.ruler_bar, 116, 338);\n    lv_obj_set_size(s_drw.ruler_bar, 524, 40);",
        "LUT ruler bar pos/size",
    )
    lut = replace_once(
        lut,
        "    lv_obj_add_event_cb(s_drw.btn_single_rst, on_single_reset_clicked, LV_EVENT_CLICKED, NULL);",
        "    lv_obj_add_event_cb(s_drw.btn_single_rst, on_single_reset_clicked, LV_EVENT_PRESSED, NULL);",
        "LUT single reset trigger",
    )
    lut = replace_once(
        lut,
        "        lv_obj_add_event_cb(sb, on_soft_seg_clicked, LV_EVENT_CLICKED, (void *)(uintptr_t)i);",
        "        lv_obj_add_event_cb(sb, on_soft_seg_clicked, LV_EVENT_PRESSED, (void *)(uintptr_t)i);",
        "LUT soft seg trigger",
    )
    lut = replace_once(
        lut,
        "    lv_obj_set_pos(s_drw.btn_group_rst, 432, 1);",
        "    lv_obj_set_pos(s_drw.btn_group_rst, 416, 1);",
        "LUT group reset x",
    )
    lut = replace_once(
        lut,
        "    lv_obj_add_event_cb(s_drw.btn_group_rst, on_group_reset_clicked, LV_EVENT_CLICKED, NULL);",
        "    lv_obj_add_event_cb(s_drw.btn_group_rst, on_group_reset_clicked, LV_EVENT_PRESSED, NULL);",
        "LUT group reset trigger",
    )
    lut = replace_once(
        lut,
        "    lv_obj_set_pos(s_drw.fine_dock, 108, 378);\n    lv_obj_set_size(s_drw.fine_dock, 532, 50);",
        "    lv_obj_set_pos(s_drw.fine_dock, 116, 378);\n    lv_obj_set_size(s_drw.fine_dock, 524, 50);",
        "LUT fine dock pos/size",
    )
    lut = replace_once(
        lut,
        "        lv_obj_add_event_cb(tile, on_fine_tile_clicked, LV_EVENT_CLICKED, (void *)(uintptr_t)i);",
        "        lv_obj_add_event_cb(tile, on_fine_tile_clicked, LV_EVENT_PRESSED, (void *)(uintptr_t)i);",
        "LUT fine tile trigger",
    )
    lut = replace_once(
        lut,
        "        zvp_ui_set_size_if_changed(s_drw.top_bar, s_drw.top_expanded ? 640 : 108, 56);",
        "        zvp_ui_set_size_if_changed(s_drw.top_bar, s_drw.top_expanded ? 632 : 108, 56);",
        "LUT top bar expanded width",
    )
    LUT.write_text(lut, encoding="utf-8")

    inp = INPUT.read_text(encoding="utf-8")
    inp = replace_once(
        inp,
        "                bool in_ruler = st->lut_ruler_active &&\n"
        "                                x >= 108 && x <= (ZVP_SCREEN_WIDTH - 1) &&\n"
        "                                y >= 338 && y <= 378;",
        "                bool in_ruler = st->lut_ruler_active &&\n"
        "                                x >= 116 && x <= (ZVP_SCREEN_WIDTH - 1) &&\n"
        "                                y >= 338 && y <= 378;",
        "input ruler hit x",
    )
    INPUT.write_text(inp, encoding="utf-8")
    print("[posefix] patch applied successfully")


if __name__ == "__main__":
    main()
