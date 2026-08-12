import os
import random
import re
import sys
import json
from datetime import datetime
import flet as ft

# ================= 1. 兼容打包的安全路径获取 =================
def get_data_filepath():
    """获取数据保存路径（确保 EXE 运行目录下读写安全）"""
    if getattr(sys, "frozen", False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "my_tips.json")

DATA_FILE = get_data_filepath()
SETTINGS_FILE = os.path.join(os.path.dirname(DATA_FILE), "my_settings.json")
DEFAULT_CATEGORIES = ["效率工具", "常用技巧", "其他"]
ALL_CATEGORY = "全部"

# ================= 2. 数据读写方法 =================
def load_tips():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_tips(tips):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(tips, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"保存文件失败: {e}")

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_settings(settings):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"保存设置失败: {e}")

QUOTES_FILE = os.path.join(os.path.dirname(DATA_FILE), "quotes.txt")

def load_quotes():
    if os.path.exists(QUOTES_FILE):
        try:
            with open(QUOTES_FILE, "r", encoding="utf-8") as f:
                return [line.strip() for line in f if line.strip()]
        except Exception:
            return ["慢慢来，比较快。"]
    return ["慢慢来，比较快。"]

# ================= 3. Flet UI 主程序 =================
def main(page: ft.Page):
    page.title = "My Tips - 个人技巧管理"
    page.window.width = 1100
    page.window.height = 750
    page.window.min_width = 800
    page.window.min_height = 600

    if getattr(sys, "frozen", False):
        icon_path = os.path.join(sys._MEIPASS, "app.ico")
    else:
        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.ico")
    if os.path.exists(icon_path):
        page.window.icon = icon_path

    AVAILABLE_FONTS = {
        "微软雅黑": "Microsoft YaHei",
        "宋体": "SimSun",
        "黑体": "SimHei",
        "楷体": "KaiTi",
        "Noto Sans SC": "Noto Sans SC",
    }

    FONT_SIZE_OFFSET = {
        "KaiTi": 4, "SimSun": 2, "SimHei": 0,
        "Microsoft YaHei": 0, "Noto Sans SC": 0,
    }
    persisted = load_settings()
    page.theme_mode = ft.ThemeMode.DARK if persisted.get("theme_mode") == "DARK" else ft.ThemeMode.LIGHT
    current_font = persisted.get("font_name", "Microsoft YaHei")
    font_size_offset = FONT_SIZE_OFFSET.get(current_font, 0)
    is_dark = page.theme_mode == ft.ThemeMode.DARK

    def fs(base):
        return base + font_size_offset

    _sidebar_labels = []

    def _build_spans(label, base, **kwargs):
        kwargs.pop("font_family", None)
        spans = []
        pattern = re.compile(
            r'([一-鿿　-〿＀-￯]+|[^一-鿿　-〿＀-￯]+)'
        )
        for segment in pattern.findall(label):
            is_cjk = bool(re.match(r'[一-鿿　-〿＀-￯]', segment))
            font = current_font if is_cjk else "Times New Roman"
            spans.append(ft.TextSpan(
                text=segment,
                style=ft.TextStyle(font_family=font, size=fs(base), **kwargs),
            ))
        return spans

    def _st(label, base, **kwargs):
        spans = _build_spans(label, base, **kwargs)
        t = ft.Text(spans=spans)
        _sidebar_labels.append((t, base))
        return t

    def apply_font(font_name):
        nonlocal current_font, font_size_offset
        current_font = font_name
        font_size_offset = FONT_SIZE_OFFSET.get(font_name, 0)
        page.theme = ft.Theme(font_family=font_name)
        page.dark_theme = ft.Theme(font_family=font_name)
        for t, base in _sidebar_labels:
            for span in t.spans:
                span.style.size = fs(base)
                if span.style.font_family != "Times New Roman":
                    span.style.font_family = font_name
        cycle_text.font_family = font_name
        cycle_text.size = fs(13)
        quote_text.font_family = font_name
        quote_text.size = fs(14)
        save_settings({
            "theme_mode": "DARK" if page.theme_mode == ft.ThemeMode.DARK else "LIGHT",
            "font_name": font_name,
        })
        render_tips()
        page.update()

    page.theme = ft.Theme(font_family=current_font)
    page.dark_theme = ft.Theme(font_family=current_font)

    theme_switch = ft.Switch(
        label="深色模式" if is_dark else "浅色模式",
        value=is_dark,
        label_text_style=ft.TextStyle(font_family=current_font, size=fs(16)),
    )

    def toggle_theme(e=None):
        page.theme_mode = (
            ft.ThemeMode.LIGHT if page.theme_mode == ft.ThemeMode.DARK else ft.ThemeMode.DARK
        )
        theme_switch.label = "浅色模式" if page.theme_mode == ft.ThemeMode.LIGHT else "深色模式"
        save_settings({
            "theme_mode": "DARK" if page.theme_mode == ft.ThemeMode.DARK else "LIGHT",
            "font_name": current_font,
        })
        page.update()

    theme_switch.on_change = toggle_theme

    quotes = load_quotes()

    def random_quote():
        quote_text.value = random.choice(quotes)
        quote_text.update()

    quote_text = ft.Text(
        random.choice(quotes),
        size=fs(14),
        font_family=current_font,
        color=ft.Colors.ON_SURFACE_VARIANT,
        text_align=ft.TextAlign.RIGHT,
    )

    def refresh_quote(e):
        random_quote()
        page.update()

    CYCLE_WORDS = ["坦坦荡荡", "颤颤巍巍", "老老实实", "畏畏缩缩"]
    cycle_index = 0

    cycle_text = ft.Text(
        f"{CYCLE_WORDS[cycle_index]}见自己。",
        size=fs(13),
        font_family=current_font,
        color=ft.Colors.ON_SURFACE_VARIANT,
    )

    def cycle_word(e):
        nonlocal cycle_index
        cycle_index = (cycle_index + 1) % len(CYCLE_WORDS)
        cycle_text.value = f"{CYCLE_WORDS[cycle_index]}见自己。"
        cycle_text.update()

    tips_list = load_tips()
    current_category = ALL_CATEGORY
    current_search = ""

    tips_list_view = ft.ListView(expand=1, spacing=10, padding=10)

    # ================= 4. 渲染技巧列表 =================
    def render_tips():
        tips_list_view.controls.clear()

        filtered_ids = set()
        for i, t in enumerate(tips_list):
            if current_category != ALL_CATEGORY and t.get("category") != current_category:
                continue
            if current_search:
                q = current_search.lower()
                if (
                    q not in t["title"].lower()
                    and q not in t["content"].lower()
                    and not any(q in tag.lower() for tag in t.get("tags", []))
                ):
                    continue
            filtered_ids.add(i)

        for idx, tip in enumerate(tips_list):
            if idx not in filtered_ids:
                continue

            def make_delete_handler(index=idx):
                return lambda e: delete_tip(index)

            def make_edit_handler(index=idx):
                return lambda e: open_edit_dialog(index)

            tags_row = ft.Row(spacing=5)
            for tag in tip.get("tags", []):
                tags_row.controls.append(
                    ft.Container(
                        content=ft.Text(
                            f"#{tag}", size=fs(14), color=ft.Colors.BLUE_200, font_family=current_font
                        ),
                        padding=ft.Padding(left=6, right=6, top=2, bottom=2),
                        bgcolor=ft.Colors.BLUE_900,
                        border_radius=4,
                    )
                )

            card = ft.Card(
                content=ft.Container(
                    content=ft.ExpansionTile(
                        title=ft.Text(
                            tip["title"], size=fs(19), weight=ft.FontWeight.BOLD, font_family=current_font
                        ),
                        subtitle=ft.Text(
                            f"分类: {tip['category']}  |  更新于: {tip.get('updated_at', '未知')}",
                            size=fs(15),
                            color=ft.Colors.GREY_400,
                            font_family=current_font,
                        ),
                        leading=ft.Icon(ft.Icons.LIGHTBULB_OUTLINE, color=ft.Colors.AMBER),
                        controls=[
                            ft.Container(
                                content=ft.Column([
                                    tags_row,
                                    ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                                    ft.Container(
                                        content=ft.Markdown(
                                            tip["content"],
                                            selectable=True,
                                            extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
                                            code_style_sheet=ft.MarkdownStyleSheet(
                                                code_text_style=ft.TextStyle(font_family="Consolas", size=fs(15)),
                                            ),
                                            md_style_sheet=ft.MarkdownStyleSheet(
                                                p_text_style=ft.TextStyle(font_family=current_font, size=fs(16)),
                                                h1_text_style=ft.TextStyle(font_family=current_font, size=fs(24), weight=ft.FontWeight.BOLD),
                                                h2_text_style=ft.TextStyle(font_family=current_font, size=fs(21), weight=ft.FontWeight.BOLD),
                                                h3_text_style=ft.TextStyle(font_family=current_font, size=fs(19), weight=ft.FontWeight.BOLD),
                                                h4_text_style=ft.TextStyle(font_family=current_font, size=fs(17), weight=ft.FontWeight.BOLD),
                                                a_text_style=ft.TextStyle(
                                                    font_family=current_font, size=fs(16),
                                                    color=ft.Colors.BLUE_200,
                                                ),
                                                blockquote_text_style=ft.TextStyle(
                                                    font_family=current_font, size=fs(15),
                                                    color=ft.Colors.ON_SURFACE_VARIANT,
                                                ),
                                                code_text_style=ft.TextStyle(font_family="Consolas", size=fs(15)),
                                                strong_text_style=ft.TextStyle(font_family=current_font, size=fs(16), weight=ft.FontWeight.BOLD),
                                                em_text_style=ft.TextStyle(font_family=current_font, size=fs(16), italic=True),
                                                del_text_style=ft.TextStyle(font_family=current_font, size=fs(16)),
                                                list_bullet_text_style=ft.TextStyle(font_family=current_font, size=fs(16)),
                                                table_head_text_style=ft.TextStyle(
                                                    font_family=current_font, size=fs(15),
                                                    weight=ft.FontWeight.BOLD,
                                                ),
                                                table_body_text_style=ft.TextStyle(font_family=current_font, size=fs(15)),
                                                block_spacing=8,
                                            ),
                                            code_theme="github-dark" if page.theme_mode == ft.ThemeMode.DARK else "github",
                                        ),
                                        padding=ft.Padding(left=14, right=14, top=10, bottom=10),
                                        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST if page.theme_mode == ft.ThemeMode.DARK else ft.Colors.SURFACE_CONTAINER_LOWEST,
                                        border_radius=6,
                                    ),
                                    ft.Divider(height=10),
                                    ft.Row([
                                        ft.IconButton(
                                            icon=ft.Icons.EDIT_OUTLINED,
                                            icon_color=ft.Colors.BLUE_200,
                                            tooltip="编辑",
                                            on_click=make_edit_handler(),
                                        ),
                                        ft.IconButton(
                                            icon=ft.Icons.DELETE_OUTLINED,
                                            icon_color=ft.Colors.RED_300,
                                            tooltip="删除",
                                            on_click=make_delete_handler(),
                                        ),
                                    ], alignment=ft.MainAxisAlignment.END),
                                ]),
                                padding=20,
                            )
                        ],
                    ),
                    border_radius=8,
                ),
                elevation=2,
            )
            tips_list_view.controls.append(card)

        page.update()

    # ================= 5. CRUD 操作 =================
    def delete_tip(index):
        def confirm_delete(e):
            tips_list.pop(index)
            save_tips(tips_list)
            confirm_dialog.open = False
            render_tips()
            show_toast("删除成功")

        confirm_dialog = ft.AlertDialog(
            title=ft.Text("确认删除", font_family=current_font),
            content=ft.Text("确定要永久删除这条技巧吗？", font_family=current_font),
            actions=[
                ft.TextButton(
                    "取消",
                    on_click=lambda e: setattr(confirm_dialog, "open", False) or page.update(),
                ),
                ft.TextButton(
                    "确认", on_click=confirm_delete, style=ft.ButtonStyle(color=ft.Colors.RED)
                ),
            ],
        )
        page.overlay.append(confirm_dialog)
        confirm_dialog.open = True
        page.update()

    # ================= 6. 弹窗表单（新增 & 编辑） =================
    def open_add_dialog(e):
        title_input = ft.TextField(label="标题*", hint_text="输入技巧名称")
        cat_dropdown = ft.Dropdown(
            label="分类",
            options=[ft.dropdown.Option(c) for c in DEFAULT_CATEGORIES],
            value=DEFAULT_CATEGORIES[0],
        )
        tags_input = ft.TextField(label="标签 (逗号分隔)", hint_text="例如：git, branch")
        content_input = ft.TextField(
            label="正文内容 (支持 Markdown)*",
            multiline=True,
            min_lines=5,
            max_lines=10,
            hint_text="在此输入具体步骤或代码段...",
        )

        def save_new(e):
            if not title_input.value or not content_input.value:
                title_input.error_text = "标题不能为空" if not title_input.value else None
                content_input.error_text = "内容不能为空" if not content_input.value else None
                page.update()
                return

            new_tip = {
                "title": title_input.value,
                "category": cat_dropdown.value,
                "tags": [t.strip() for t in tags_input.value.split(",") if t.strip()],
                "content": content_input.value,
                "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            }
            tips_list.insert(0, new_tip)
            save_tips(tips_list)
            add_dialog.open = False
            render_tips()
            show_toast("添加成功")

        add_dialog = ft.AlertDialog(
            title=ft.Text("添加新技巧", font_family=current_font),
            content=ft.Column(
                [title_input, cat_dropdown, tags_input, content_input], tight=True, spacing=10
            ),
            actions=[
                ft.TextButton(
                    "取消",
                    on_click=lambda e: setattr(add_dialog, "open", False) or page.update(),
                ),
                ft.Button("保存", on_click=save_new, bgcolor=ft.Colors.BLUE),
            ],
        )
        page.overlay.append(add_dialog)
        add_dialog.open = True
        page.update()

    def open_edit_dialog(index):
        target = tips_list[index]
        title_input = ft.TextField(label="标题*", value=target["title"])
        cat_dropdown = ft.Dropdown(
            label="分类",
            options=[ft.dropdown.Option(c) for c in DEFAULT_CATEGORIES],
            value=target["category"],
        )
        tags_input = ft.TextField(
            label="标签 (逗号分隔)", value=", ".join(target.get("tags", []))
        )
        content_input = ft.TextField(
            label="正文内容 (支持 Markdown)*",
            multiline=True,
            min_lines=5,
            max_lines=10,
            value=target["content"],
        )

        def update_existing(e):
            if not title_input.value or not content_input.value:
                return
            target["title"] = title_input.value
            target["category"] = cat_dropdown.value
            target["tags"] = [t.strip() for t in tags_input.value.split(",") if t.strip()]
            target["content"] = content_input.value
            target["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")

            save_tips(tips_list)
            edit_dialog.open = False
            render_tips()
            show_toast("更新成功")

        edit_dialog = ft.AlertDialog(
            title=ft.Text("编辑技巧", font_family=current_font),
            content=ft.Column(
                [title_input, cat_dropdown, tags_input, content_input], tight=True, spacing=10
            ),
            actions=[
                ft.TextButton(
                    "取消",
                    on_click=lambda e: setattr(edit_dialog, "open", False) or page.update(),
                ),
                ft.Button("保存修改", on_click=update_existing, bgcolor=ft.Colors.BLUE),
            ],
        )
        page.overlay.append(edit_dialog)
        edit_dialog.open = True
        page.update()

    def show_toast(text):
        page.overlay.append(ft.SnackBar(ft.Text(text, font_family=current_font), open=True))
        page.update()

    def open_about_dialog(e):
        about_file = os.path.join(os.path.dirname(DATA_FILE), "acding.txt")
        try:
            with open(about_file, "r", encoding="utf-8") as f:
                about_text = f.read()
        except Exception:
            about_text = "无法读取说明文件。"

        about_dialog = ft.AlertDialog(
            title=ft.Text("关于 My Tips", font_family=current_font, size=fs(20)),
            content=ft.Markdown(
                about_text,
                selectable=True,
                extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
                md_style_sheet=ft.MarkdownStyleSheet(
                    p_text_style=ft.TextStyle(font_family=current_font, size=fs(16)),
                    h1_text_style=ft.TextStyle(font_family=current_font, size=fs(22), weight=ft.FontWeight.BOLD),
                    h2_text_style=ft.TextStyle(font_family=current_font, size=fs(19), weight=ft.FontWeight.BOLD),
                    strong_text_style=ft.TextStyle(font_family=current_font, size=fs(16), weight=ft.FontWeight.BOLD),
                ),
            ),
            actions=[
                ft.TextButton(
                    "关闭",
                    on_click=lambda e: setattr(about_dialog, "open", False) or page.update(),
                ),
            ],
        )
        page.overlay.append(about_dialog)
        about_dialog.open = True
        page.update()

    # ================= 7. 侧边栏事件 =================
    def on_search_change(e):
        nonlocal current_search
        current_search = e.control.value
        render_tips()

    def on_category_change(e):
        nonlocal current_category
        current_category = e.control.value
        render_tips()

    def on_keyboard(e: ft.KeyboardEvent):
        if e.ctrl and e.shift and e.key == "Z":
            page.window.minimized = True
            page.update()
        elif e.ctrl and e.shift and e.key == "X":
            page.window.minimized = False
            page.window.full_screen = True
            page.update()

    # ================= 8. 主界面布局 =================
    left_panel = ft.Container(
        content=ft.Column([
            ft.ListTile(
                leading=ft.Icon(ft.Icons.LIGHTBULB, color=ft.Colors.AMBER_400, size=32),
                title=_st("My Tips", 25, weight=ft.FontWeight.BOLD, font_family=current_font),
            ),
            ft.Divider(height=10),
            _st("搜索过滤", 17, weight=ft.FontWeight.NORMAL, color=ft.Colors.ON_SURFACE_VARIANT, font_family=current_font),
            ft.TextField(
                hint_text=" ",
                prefix_icon=ft.Icons.SEARCH,
                on_change=on_search_change,
                content_padding=10,
            ),
            ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
            _st("分类筛选", 17, weight=ft.FontWeight.NORMAL, color=ft.Colors.ON_SURFACE_VARIANT, font_family=current_font),
            ft.Dropdown(
                options=[ft.dropdown.Option(ALL_CATEGORY)]
                + [ft.dropdown.Option(c) for c in DEFAULT_CATEGORIES],
                value=ALL_CATEGORY,
                on_select=on_category_change,
            ),
            ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
            _st("字体选择", 17, weight=ft.FontWeight.NORMAL, color=ft.Colors.ON_SURFACE_VARIANT, font_family=current_font),
            ft.Dropdown(
                options=[ft.dropdown.Option(label) for label in AVAILABLE_FONTS],
                value={v: k for k, v in AVAILABLE_FONTS.items()}.get(current_font, "微软雅黑"),
                on_select=lambda e: apply_font(AVAILABLE_FONTS[e.control.value]),
            ),
            ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
            ft.Button(
                "新增小技巧",
                icon=ft.Icons.ADD,
                on_click=open_add_dialog,
                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8), padding=15),
                color=ft.Colors.WHITE,
                bgcolor=ft.Colors.BLUE_800,
            ),
            ft.Divider(height=6, color=ft.Colors.TRANSPARENT),
            ft.Row([
                ft.IconButton(
                    icon=ft.Icons.AUTORENEW,
                    icon_size=16,
                    icon_color=ft.Colors.ON_SURFACE_VARIANT,
                    on_click=cycle_word,
                    tooltip="切换",
                    style=ft.ButtonStyle(padding=0),
                ),
                cycle_text,
            ], spacing=4),
            ft.Container(expand=True),
            ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
            ft.Row([
                ft.Icon(ft.Icons.BRIGHTNESS_6, color=ft.Colors.GREY_400),
                theme_switch,
            ], alignment=ft.MainAxisAlignment.START),
            ft.Button(
                "关于 My Tips",
                icon=ft.Icons.INFO_OUTLINED,
                on_click=open_about_dialog,
                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8), padding=12),
                color=ft.Colors.ON_SURFACE_VARIANT,
            ),
        ], spacing=10),
        width=280,
        bgcolor=ft.Colors.SURFACE_CONTAINER,
        padding=15,
        border_radius=10,
    )

    main_layout = ft.Row([
        left_panel,
        ft.VerticalDivider(width=10, color=ft.Colors.TRANSPARENT),
        ft.Column([
            ft.Row([
                _st("技巧列表", 21, weight=ft.FontWeight.BOLD, font_family=current_font),
                ft.Container(expand=True),
                ft.Row([
                    quote_text,
                    ft.IconButton(
                        icon=ft.Icons.REFRESH,
                        icon_size=18,
                        icon_color=ft.Colors.ON_SURFACE_VARIANT,
                        on_click=refresh_quote,
                        tooltip="换一句",
                        style=ft.ButtonStyle(padding=0),
                    ),
                ], spacing=2, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ]),
            tips_list_view,
        ], expand=True),
    ], expand=True)

    page.add(main_layout)
    page.on_keyboard_event = on_keyboard
    render_tips()

# ================= 9. 启动入口 =================
if __name__ == "__main__":
    ft.run(main)
