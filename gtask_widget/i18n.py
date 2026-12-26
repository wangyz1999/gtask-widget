"""Lightweight localization helper (auto-detects system language; Simplified Chinese and English)."""

from __future__ import annotations

import locale
from datetime import date

SUPPORTED_LANGUAGES = [("zh", "简体中文"), ("en", "English")]
LANGUAGE_CHOICES = ("system", "zh", "en")

_WEEKDAYS_ZH = ("周一", "周二", "周三", "周四", "周五", "周六", "周日")
_WEEKDAYS_EN = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
_MONTHS_EN = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")

_STRINGS: dict[str, dict[str, str]] = {
    "zh": {
        # app / tray
        "app.desc": "{app}：常驻桌面的 Google 任务小组件。",
        "arg.demo": "使用示例任务运行，无需登录 Google 账号",
        "tray.tooltip": "{app} - Google 任务",
        "tray.hide": "隐藏小组件",
        "tray.show": "显示小组件",
        "tray.refresh": "刷新",
        "tray.quit": "退出",
        "tray.hidden_hint": "仍在系统托盘中运行，点击托盘图标即可重新显示小组件。",

        # api / backend / auth
        "api.http_error": "Google 任务返回错误（HTTP {code}）",
        "api.offline": "无法连接 Google（{reason}）",
        "backend.offline": "当前处于离线状态，正在显示本地缓存的任务。",
        "backend.error": "出现错误：{err}",
        "auth.read_client_err": "无法读取该文件：{err}",
        "auth.bad_client": "该文件不是有效的 Google OAuth 客户端配置（缺少 client_id）。",
        "auth.not_signed_in": "尚未登录",
        "auth.expired": "Google 登录已过期，请重新登录。",
        "auth.refresh_failed": "刷新登录状态失败：{err}",
        "auth.cancelled": "已取消登录",
        "auth.timeout": "登录超时，请重试。",
        "auth.access_denied": "未授予访问权限。",
        "auth.failed": "登录失败：{err}",
        "auth.no_scope": "未授予查看和编辑 Google 任务的权限。",
        "auth.no_refresh_token": "Google 未返回刷新令牌，请重试。",
        "auth.state_mismatch": "登录响应与当前请求不匹配。",
        "auth.page.lang": "zh-CN",
        "auth.page.ok_title": "登录成功",
        "auth.page.ok_body": "可以关闭此标签页了，任务正在小组件中加载。",
        "auth.page.err_title": "登录未完成",
        "auth.page.err_suffix": "<br>请返回小组件后重试。",

        # chips / glass / theme / font
        "chip.all": "全部",
        "chip.today": "今天",
        "chip.upcoming": "即将到期",
        "chip.overdue": "已逾期",
        "chip.nodate": "无日期",
        "glass.clear": "通透",
        "glass.balanced": "适中",
        "glass.solid": "磨砂",

        # dialogs
        "dialog.task_fallback": "任务",
        "dialog.close_tip": "关闭 (Esc)",
        "dialog.title_ph": "标题",
        "dialog.notes_ph": "添加备注",
        "dialog.remove_date_tip": "移除日期",
        "dialog.add_due": "  添加截止日期",
        "dialog.delete": "删除",
        "dialog.cancel": "取消",
        "dialog.save": "保存",

        # task row & widgets
        "task.untitled": "无标题",
        "task.set_due_tip": "设置截止日期",
        "task.delete_tip": "删除",
        "task.subtask_ph": "输入子任务标题，按回车添加",
        "check.mark_done": "标记为已完成",
        "check.mark_undone": "标记为未完成",
        "date.menu_title": "截止日期",
        "date.today": "今天",
        "date.tomorrow": "明天",
        "date.yesterday": "昨天",
        "date.remove": "移除日期",

        # header / filter / pages
        "header.filter_tip": "筛选与搜索 (Ctrl+F)",
        "header.refresh_tip": "刷新 (F5)",
        "header.menu_tip": "菜单",
        "header.search_ph": "搜索任务",
        "header.all_lists": "全部清单",
        "header.tasks_fallback": "任务",
        "header.open_count": "{n} 项待办",
        "header.offline": "离线",
        "header.add_to_list": "添加任务到「{title}」",
        "header.add_task": "添加任务",
        "header.sort_by_date_tip": "按截止日期排序（点击切换为自定义顺序）",
        "header.sort_my_order_tip": "自定义顺序（点击按截止日期排序）",

        "signin.title": "Google 任务，常驻桌面",
        "signin.body": "连接 Google 账号，即可直接在桌面查看、勾选和添加 Google 任务。",
        "signin.body_waiting": "请在浏览器中完成登录，然后返回此处。",
        "signin.primary": "连接 Google 账号",
        "signin.copy_link": "复制登录链接",
        "signin.cancel": "取消",
        "signin.foot": "登录将在浏览器中进行，本应用不会获取你的密码。",
        "signin.link_copied": "链接已复制，请粘贴到浏览器中打开。",

        "setup.title": "还差最后一步",
        "setup.body": "此构建未内置 Google OAuth 客户端配置。请选择你在 Google Cloud Console 中创建的 client_secret.json 文件。",
        "setup.primary": "选择 client_secret.json…",
        "setup.secondary": "如何获取？",
        "setup.foot": "该文件仅保存在本机。",
        "setup.file_dialog_title": "选择 OAuth 客户端文件",
        "setup.file_filter": "JSON 文件 (*.json)",

        # lists / sections / empty / toasts
        "completed.header": "  已完成（{n}）",
        "section.show_only": "仅显示「{title}」",
        "empty.no_match_title": "没有匹配的任务",
        "empty.caught_up_title": "全部完成啦",
        "empty.no_match_sub": "请尝试其他筛选条件或搜索词。",
        "empty.caught_up_sub": "在上方添加任务即可开始。",
        "empty.loading_sub": "正在加载清单…",
        "toast.no_list": "暂无任务清单，请尝试刷新。",
        "toast.added_to": "已添加到「{title}」",
        "toast.deleted": "任务已删除",
        "toast.undo": "撤销",
        "toast.startup_err": "无法更改开机自启设置：{err}",

        # task context menu & prompts
        "menu.edit_details": "编辑详情…",
        "menu.add_subtask": "添加子任务",
        "menu.rename": "重命名",
        "menu.open_google": "在 Google Tasks 中打开",
        "menu.delete": "删除",
        "prompt.new_list_title": "新建清单",
        "prompt.new_list_ph": "清单名称",
        "prompt.new_list_ok": "创建",
        "menu.new_list": "新建清单…",

        # more menu
        "menu.theme": "主题",
        "menu.theme_dark": "深色",
        "menu.theme_light": "浅色",
        "menu.theme_system": "跟随系统",
        "menu.glass": "毛玻璃",
        "menu.blur": "背景模糊",
        "menu.language": "语言",
        "menu.lang_system": "跟随系统",
        "menu.placement": "显示位置",
        "menu.on_desktop": "固定在桌面",
        "menu.on_top": "始终置顶",
        "menu.lock_pos": "锁定位置",
        "menu.reset_pos": "重置位置",
        "menu.refresh_every": "自动刷新",
        "menu.minutes": "{n} 分钟",
        "menu.startup": "开机自启",
        "menu.open_tasks": "打开 Google Tasks",
        "menu.hide": "隐藏小组件",
        "menu.sign_out": "退出登录",
        "menu.about": "关于 {app} {version}",
        "menu.quit": "退出",

        # demo data
        "demo.list_mine": "我的任务",
        "demo.list_work": "工作",
        "demo.list_groceries": "采购清单",
        "demo.t_hike": "规划周末徒步",
        "demo.t_hike_notes": "查看路线情况与停车信息",
        "demo.t_filter": "准备净水器",
        "demo.t_lamp": "给头灯充电",
        "demo.t_mom": "给妈妈打电话",
        "demo.t_passport": "办理护照换新",
        "demo.t_passport_notes": "证件照放在书桌最上面的抽屉里",
        "demo.t_book": "阅读《程序员修炼之道》",
        "demo.t_dentist": "预约牙科检查",
        "demo.t_pr": "审阅待合并的 PR",
        "demo.t_roadmap": "起草 Q4 产品路线图",
        "demo.t_roadmap_notes": "重点关注新用户引导转化率",
        "demo.t_slides": "准备周五同步会演示文稿",
        "demo.t_design": "回复设计评审意见",
        "demo.t_weekly": "发送本周工作周报",
        "demo.g_milk": "燕麦奶",
        "demo.g_avocado": "牛油果",
        "demo.g_coffee": "咖啡豆",
        "demo.g_bread": "酸面包",
        "demo.g_eggs": "鸡蛋",
    },
    "en": {
        "app.desc": "{app}: Google Tasks on your desktop.",
        "arg.demo": "run with sample tasks, no Google account needed",
        "tray.tooltip": "{app}",
        "tray.hide": "Hide widget",
        "tray.show": "Show widget",
        "tray.refresh": "Refresh",
        "tray.quit": "Quit",
        "tray.hidden_hint": "Still running here. Click the tray icon to bring the widget back.",

        "api.http_error": "Google Tasks returned HTTP {code}",
        "api.offline": "Can't reach Google ({reason})",
        "backend.offline": "You're offline. Showing saved tasks.",
        "backend.error": "Something went wrong: {err}",
        "auth.read_client_err": "Couldn't read that file: {err}",
        "auth.bad_client": "That file doesn't look like a Google OAuth client (no client_id).",
        "auth.not_signed_in": "Not signed in",
        "auth.expired": "Your Google sign-in expired. Please sign in again.",
        "auth.refresh_failed": "Couldn't refresh sign-in: {err}",
        "auth.cancelled": "Sign-in cancelled",
        "auth.timeout": "Sign-in timed out. Please try again.",
        "auth.access_denied": "Access was not granted.",
        "auth.failed": "Sign-in failed: {err}",
        "auth.no_scope": "Permission to view and edit your tasks wasn't granted.",
        "auth.no_refresh_token": "Google didn't return a refresh token. Please try again.",
        "auth.state_mismatch": "The sign-in response didn't match this request.",
        "auth.page.lang": "en",
        "auth.page.ok_title": "You're signed in",
        "auth.page.ok_body": "You can close this tab. Your tasks are loading in the widget.",
        "auth.page.err_title": "Sign-in didn't finish",
        "auth.page.err_suffix": "<br>Go back to the widget and try again.",

        "chip.all": "All",
        "chip.today": "Today",
        "chip.upcoming": "Upcoming",
        "chip.overdue": "Overdue",
        "chip.nodate": "No date",
        "glass.clear": "Clear",
        "glass.balanced": "Balanced",
        "glass.solid": "Frosted",

        "dialog.task_fallback": "TASK",
        "dialog.close_tip": "Close (Esc)",
        "dialog.title_ph": "Title",
        "dialog.notes_ph": "Add details",
        "dialog.remove_date_tip": "Remove date",
        "dialog.add_due": "  Add due date",
        "dialog.delete": "Delete",
        "dialog.cancel": "Cancel",
        "dialog.save": "Save",

        "task.untitled": "Untitled",
        "task.set_due_tip": "Set due date",
        "task.delete_tip": "Delete",
        "task.subtask_ph": "Subtask title, then Enter",
        "check.mark_done": "Mark done",
        "check.mark_undone": "Mark not done",
        "date.menu_title": "Due date",
        "date.today": "Today",
        "date.tomorrow": "Tomorrow",
        "date.yesterday": "Yesterday",
        "date.remove": "Remove date",

        "header.filter_tip": "Filter and search (Ctrl+F)",
        "header.refresh_tip": "Refresh (F5)",
        "header.menu_tip": "Menu",
        "header.search_ph": "Search tasks",
        "header.all_lists": "All lists",
        "header.tasks_fallback": "Tasks",
        "header.open_count": "{n} open",
        "header.offline": "offline",
        "header.add_to_list": "Add a task to {title}",
        "header.add_task": "Add a task",
        "header.sort_by_date_tip": "Sorted by due date (click for your order)",
        "header.sort_my_order_tip": "Your order (click to sort by due date)",

        "signin.title": "Your tasks, on your desktop",
        "signin.body": "Connect your Google account to see, check off and add Google Tasks right here.",
        "signin.body_waiting": "Finish signing in in your browser, then come back here.",
        "signin.primary": "Connect Google account",
        "signin.copy_link": "Copy sign-in link",
        "signin.cancel": "Cancel",
        "signin.foot": "Sign-in happens in your browser. This app never sees your password.",
        "signin.link_copied": "Link copied. Paste it into your browser.",

        "setup.title": "One more step",
        "setup.body": "This build doesn't include a Google OAuth client. Choose the client_secret.json you created in Google Cloud Console.",
        "setup.primary": "Choose client_secret.json…",
        "setup.secondary": "How do I get one?",
        "setup.foot": "The file stays on this computer.",
        "setup.file_dialog_title": "Choose OAuth client file",
        "setup.file_filter": "JSON files (*.json)",

        "completed.header": "  Completed  ({n})",
        "section.show_only": "Show only {title}",
        "empty.no_match_title": "No matching tasks",
        "empty.caught_up_title": "All caught up",
        "empty.no_match_sub": "Try a different filter or search.",
        "empty.caught_up_sub": "Add a task above to get started.",
        "empty.loading_sub": "Loading your lists…",
        "toast.no_list": "No task list yet. Try refreshing.",
        "toast.added_to": "Added to {title}",
        "toast.deleted": "Task deleted",
        "toast.undo": "Undo",
        "toast.startup_err": "Couldn't change startup setting: {err}",

        "menu.edit_details": "Edit details…",
        "menu.add_subtask": "Add subtask",
        "menu.rename": "Rename",
        "menu.open_google": "Open in Google Tasks",
        "menu.delete": "Delete",
        "prompt.new_list_title": "New list",
        "prompt.new_list_ph": "List name",
        "prompt.new_list_ok": "Create",
        "menu.new_list": "New list…",

        "menu.theme": "Theme",
        "menu.theme_dark": "Dark",
        "menu.theme_light": "Light",
        "menu.theme_system": "Match Windows",
        "menu.glass": "Glass",
        "menu.blur": "Blur background",
        "menu.language": "Language",
        "menu.lang_system": "Match system",
        "menu.placement": "Placement",
        "menu.on_desktop": "On desktop",
        "menu.on_top": "Always on top",
        "menu.lock_pos": "Lock position",
        "menu.reset_pos": "Reset position",
        "menu.refresh_every": "Refresh every",
        "menu.minutes": "{n} minute{s}",
        "menu.startup": "Start with Windows",
        "menu.open_tasks": "Open Google Tasks",
        "menu.hide": "Hide widget",
        "menu.sign_out": "Sign out",
        "menu.about": "About {app} {version}",
        "menu.quit": "Quit",

        "demo.list_mine": "My Tasks",
        "demo.list_work": "Work",
        "demo.list_groceries": "Groceries",
        "demo.t_hike": "Plan weekend hike",
        "demo.t_hike_notes": "Check trail conditions and parking",
        "demo.t_filter": "Pack water filter",
        "demo.t_lamp": "Charge headlamp",
        "demo.t_mom": "Call Mom",
        "demo.t_passport": "Renew passport",
        "demo.t_passport_notes": "Photos are in the top drawer",
        "demo.t_book": "Read “The Pragmatic Programmer”",
        "demo.t_dentist": "Book dentist appointment",
        "demo.t_pr": "Review open pull requests",
        "demo.t_roadmap": "Draft Q4 roadmap",
        "demo.t_roadmap_notes": "Focus on onboarding metrics",
        "demo.t_slides": "Prepare slides for the Friday sync",
        "demo.t_design": "Reply to design feedback",
        "demo.t_weekly": "Send weekly update",
        "demo.g_milk": "Oat milk",
        "demo.g_avocado": "Avocados",
        "demo.g_coffee": "Coffee beans",
        "demo.g_bread": "Sourdough bread",
        "demo.g_eggs": "Eggs",
    },
}

_lang = "en"


def detect_system_language() -> str:
    """Return 'zh' if the OS locale or UI language is Chinese, otherwise 'en'."""
    candidates: list[str] = []
    try:
        from PySide6.QtCore import QLocale
        loc = QLocale.system()
        candidates.append(loc.name())
        candidates.extend(loc.uiLanguages())
    except Exception:  # noqa: BLE001
        pass
    try:
        name = locale.getlocale()[0]
        if name:
            candidates.append(name)
    except Exception:  # noqa: BLE001
        pass
    for c in candidates:
        low = c.replace("_", "-").casefold()
        if low.startswith("zh") or "chinese" in low:
            return "zh"
    return "en"


def resolve_language(setting: str) -> str:
    if setting in _STRINGS:
        return setting
    return detect_system_language()


def language_options() -> list[tuple[str, str]]:
    return [("system", tr("menu.lang_system"))] + SUPPORTED_LANGUAGES


def set_language(lang: str) -> None:
    global _lang
    _lang = lang if lang in _STRINGS else detect_system_language()


def current_language() -> str:
    return _lang


def is_zh() -> bool:
    return _lang == "zh"


def tr(key: str, **kwargs) -> str:
    table = _STRINGS.get(_lang, _STRINGS["zh"])
    text = table.get(key) or _STRINGS["en"].get(key) or key
    return text.format(**kwargs) if kwargs else text


def weekday_short(d: date) -> str:
    return (_WEEKDAYS_ZH if is_zh() else _WEEKDAYS_EN)[d.weekday()]


def format_today(d: date) -> str:
    if is_zh():
        return f"{d.month}月{d.day}日 {weekday_short(d)}"
    return f"{weekday_short(d)}, {_MONTHS_EN[d.month - 1]} {d.day}"


def format_due_short(d: date, today: date) -> tuple[str, str]:
    delta = (d - today).days
    if delta == 0:
        return tr("date.today"), "today"
    if delta == 1:
        return tr("date.tomorrow"), "soon"
    if delta == -1:
        return tr("date.yesterday"), "overdue"
    if 1 < delta < 7:
        return weekday_short(d), "soon"
    if is_zh():
        text = f"{d.year}年{d.month}月{d.day}日" if d.year != today.year else f"{d.month}月{d.day}日"
    else:
        text = f"{_MONTHS_EN[d.month - 1]} {d.day}"
        if d.year != today.year:
            text += f", {d.year}"
    return text, "overdue" if delta < 0 else "later"


def format_due_full(d: date) -> str:
    if is_zh():
        return f"{d.year}年{d.month}月{d.day}日 {weekday_short(d)}"
    return f"{weekday_short(d)}, {_MONTHS_EN[d.month - 1]} {d.day}, {d.year}"


def format_next_week(mon: date) -> str:
    if is_zh():
        return f"下周（{mon.month}月{mon.day}日 {weekday_short(mon)}）"
    return f"Next week ({weekday_short(mon)}, {_MONTHS_EN[mon.month - 1]} {mon.day})"


def chip_label(key: str) -> str:
    return tr(f"chip.{key}")


def glass_label(key: str) -> str:
    return tr(f"glass.{key}")


def refresh_minutes_label(mins: int) -> str:
    return tr("menu.minutes", n=mins, s="s" if mins > 1 else "")
