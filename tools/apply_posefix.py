#!/usr/bin/env python3
"""Patch ZVE10-Plugin pose top bar: lower bar, widen close button, trigger top buttons on press."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RUNTIME = ROOT / "include" / "zvp_runtime.h"
POSE = ROOT / "src" / "ui" / "page_pose.c"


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
    print("[posefix] patch applied successfully")


if __name__ == "__main__":
    main()
