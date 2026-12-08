import random
import string
import flet as ft

ALPHABET = string.digits + string.ascii_uppercase

def convert_with_steps(num_str: str, base_from: int, base_to: int) -> tuple[str, str]:
    num_str = num_str.upper().strip()
    lines = []

    if base_from != 10:
        lines.append(f"◈ ЭТАП 1 · Декодирование {num_str} (основание {base_from}) → 10-чная")
        total = 0
        length = len(num_str)
        parts = []
        for i, char in enumerate(num_str):
            power = length - 1 - i
            val = ALPHABET.index(char)
            total += val * (base_from**power)
            parts.append(f"{val}·{base_from}^{power}")
        lines.append("   Разложение: " + " + ".join(parts))
        lines.append(f"   Десятичное значение: {total}\n")
        dec_value = total
    else:
        dec_value = int(num_str)

    if base_to != 10:
        stage = "ЭТАП 2" if base_from != 10 else "ЭТАП 1"
        lines.append(f"◈ {stage} · Синтез {dec_value} (10) → основание {base_to}")
        if dec_value == 0:
            final_res = "0"
            lines.append("   Нулевое значение инвариантно: 0")
        else:
            remainders = []
            temp = dec_value
            while temp > 0:
                q, r = divmod(temp, base_to)
                sym = ALPHABET[r]
                lines.append(f"   {temp} ÷ {base_to} = {q} │ ост: {r} → [{sym}]")
                remainders.append(sym)
                temp = q
            final_res = "".join(reversed(remainders))
            lines.append(f"\n   ✦ Сборка снизу вверх: {final_res}")
    else:
        final_res = str(dec_value)

    return final_res, "\n".join(lines)

def convert_infinite(digits_list: list[int], base_from: int, base_to: int) -> tuple[str, str]:
    lines = []
    src_repr = " ".join(str(d) for d in digits_list)

    if base_from != 10:
        lines.append(f"◈ ЭТАП 1 · Разряды [{src_repr}] (осн. {base_from}) → 10-чная")
        total = 0
        length = len(digits_list)
        for i, val in enumerate(digits_list):
            total += val * (base_from ** (length - 1 - i))
        lines.append(f"   Десятичное значение: {total}\n")
        dec_value = total
    else:
        dec_value = 0
        for val in digits_list:
            dec_value = dec_value * 10 + val

    if base_to != 10:
        lines.append(f"◈ ЭТАП 2 · Синтез {dec_value} (10) → основание {base_to}")
        if dec_value == 0:
            final_res = "0"
        else:
            remainders = []
            temp = dec_value
            step = 0
            while temp > 0:
                q, r = divmod(temp, base_to)
                sym = ALPHABET[r] if (base_to <= 36 and r < 36) else str(r)
                if step < 120:
                    lines.append(f"   {temp} ÷ {base_to} = {q} │ ост: [{sym}]")
                remainders.append(sym)
                temp = q
                step += 1
            if step >= 120:
                lines.append(f"   ... (показаны первые 120 шагов из {step})")
            rev = list(reversed(remainders))
            final_res = "".join(rev) if base_to <= 36 else " ".join(rev)
            lines.append(f"\n   ✦ Итог: {final_res}")
    else:
        final_res = str(dec_value)

    return final_res, "\n".join(lines)

def main(page: ft.Page):
    page.title = "Калькулятор СС · ЕГЭ"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0B0E14"
    page.scroll = ft.ScrollMode.ADAPTIVE
    page.padding = 16

    state = {"task": None, "ok": 0, "all": 0, "streak": 0}

    def notify(msg: str, is_err=False):
        page.snack_bar = ft.SnackBar(
            ft.Text(msg, color="#FFFFFF"),
            bgcolor="#F43F5E" if is_err else "#7C3AED",
        )
        page.snack_bar.open = True
        page.update()

    # --- ВКЛАДКА 1: ВЫЧИСЛИТЕЛЬ 2-36 ---
    in_num = ft.TextField(label="Исходное число", value="14E", border_color="#7C3AED")
    dd_from = ft.Dropdown(
        label="Из", value="36", width=110,
        options=[ft.dropdown.Option(str(i)) for i in range(2, 37)],
    )
    dd_to = ft.Dropdown(
        label="В", value="16", width=110,
        options=[ft.dropdown.Option(str(i)) for i in range(2, 37)],
    )
    res_badge = ft.Text("Ответ: —", size=18, weight=ft.FontWeight.BOLD, color="#A78BFA")
    steps_box = ft.Text("", selectable=True, font_family="monospace", size=13)

    def calc_studio(_):
        raw = (in_num.value or "").strip().upper()
        if not raw:
            return notify("Введите число для перевода", True)
        b1, b2 = int(dd_from.value), int(dd_to.value)
        if any(ch not in ALPHABET[:b1] for ch in raw):
            return notify(f"Допустимый алфавит для осн. {b1}: {ALPHABET[:b1]}", True)
        ans, log = convert_with_steps(raw, b1, b2)
        res_badge.value = f"Ответ: {ans} ({b2})"
        steps_box.value = log
        page.update()

    def swap_studio(_):
        dd_from.value, dd_to.value = dd_to.value, dd_from.value
        page.update()

    box_studio = ft.Container(steps_box, bgcolor="#151A25", padding=12, border_radius=12)

    view_studio = ft.Column([
        ft.Text("Вычислитель систем (2–36)", size=22, weight=ft.FontWeight.BOLD),
        in_num,
        ft.Row([dd_from, dd_to, ft.IconButton(ft.Icons.SWAP_HORIZ, on_click=swap_studio)]),
        ft.Row([
            ft.Button("✦ Вычислить", on_click=calc_studio, bgcolor="#7C3AED", color="#FFFFFF"),
            ft.OutlinedButton("Копировать", on_click=lambda _: (page.set_clipboard(res_badge.value), notify("Скопировано!"))),
        ]),
        res_badge,
    box_studio,
    ], spacing=12)


    # --- ВКЛАДКА 2: БЕСКОНЕЧНЫЕ СИСТЕМЫ (2-∞) ---
    inf_num = ft.TextField(label="Разряды (через пробел для осн. > 36)", value="1 0", border_color="#7C3AED")
    inf_b1 = ft.TextField(label="Из основания", value="1012030120", width=155, keyboard_type=ft.KeyboardType.NUMBER)
    inf_b2 = ft.TextField(label="В основание", value="2", width=155, keyboard_type=ft.KeyboardType.NUMBER)
    inf_badge = ft.Text("Ответ: —", size=17, weight=ft.FontWeight.BOLD, color="#A78BFA")
    inf_log = ft.Text("", selectable=True, font_family="monospace", size=13)

    def calc_inf(_):
        raw = (inf_num.value or "").strip().upper()
        s1, s2 = (inf_b1.value or "").strip(), (inf_b2.value or "").strip()
        if not raw or not s1.isdigit() or not s2.isdigit():
            return notify("Проверьте число и основания (≥ 2)", True)
        b1, b2 = int(s1), int(s2)
        if b1 < 2 or b2 < 2:
            return notify("Минимальное основание — 2", True)
        digits = []
        if " " in raw or "-" in raw:
            for tok in raw.replace("-", " ").split():
                val = int(tok) if tok.isdigit() else (ALPHABET.index(tok) if len(tok) == 1 and tok in ALPHABET else -1)
                if val < 0 or val >= b1:
                    return notify(f"Некорректный разряд «{tok}» для основания {b1}", True)
                digits.append(val)
        elif b1 <= 36:
            for ch in raw:
                if ch not in ALPHABET[:b1]:
                    return notify(f"Символ «{ch}» недопустим для осн. {b1}", True)
                digits.append(ALPHABET.index(ch))
        else:
            if not raw.isdigit() or int(raw) >= b1:
                return notify("Разделите разряды пробелом или уменьшите значение < основания", True)
            digits.append(int(raw))

        ans, log = convert_infinite(digits, b1, b2)
        inf_badge.value = f"Ответ: {ans}"
        inf_log.value = log
        page.update()

    box_inf = ft.Container(inf_log, bgcolor="#151A25", padding=12, border_radius=12)

    view_inf = ft.Column([
        ft.Text("Системы счисления (2 → ∞)", size=22, weight=ft.FontWeight.BOLD),
        inf_num,
        ft.Row([inf_b1, inf_b2], wrap=True),
        ft.Button("∞ Вычислить", on_click=calc_inf, bgcolor="#7C3AED", color="#FFFFFF"),
        inf_badge,
    box_inf,
    ], spacing=12, visible=False)

    # --- ВКЛАДКА 3: АРЕНА ЕГЭ ---
    arena_lvl = ft.Dropdown(
        label="Сложность", value="Экзамен (2–16)",
        options=[
            ft.dropdown.Option("Базовый (2, 8, 10, 16)"),
            ft.dropdown.Option("Экзамен (2–16)"),
            ft.dropdown.Option("Хардкор (2–36)"),
        ],
    )
    arena_stat = ft.Text("Точность: 0 / 0  |  🔥 Серия: 0", color="#10B981", weight=ft.FontWeight.BOLD)
    arena_q = ft.Text("", size=16, weight=ft.FontWeight.BOLD)
    arena_ans = ft.TextField(label="Ваш ответ", border_color="#7C3AED")
    arena_res = ft.Text("")
    arena_log = ft.Text("", selectable=True, font_family="monospace", size=13)

    def new_task(_=None):
        lvl = arena_lvl.value
        if "Базовый" in lvl:
            b1, b2 = random.sample([2, 8, 10, 16], 2)
            num = random.randint(18, 220)
        elif "Экзамен" in lvl:
            b1, b2 = random.sample(range(2, 17), 2)
            num = random.randint(30, 520)
        else:
            b1, b2 = random.sample(range(2, 37), 2)
            num = random.randint(60, 1400)
        src, _ = convert_with_steps(str(num), 10, b1)
        dst, log = convert_with_steps(src, b1, b2)
        state["task"] = {"ans": dst, "log": log, "done": False}
        arena_q.value = f"Переведите {src} из {b1}-ричной в {b2}-ричную систему:"
        arena_ans.value = ""
        arena_res.value = ""
        arena_log.value = ""
        page.update()

    def check_task(_):
        t = state["task"]
        if not t or not (arena_ans.value or "").strip():
            return
        u = arena_ans.value.strip().upper()
        if not t["done"]:
            state["all"] += 1
            if u == t["ans"]:
                state["ok"] += 1
                state["streak"] += 1
            else:
                state["streak"] = 0
            t["done"] = True
            arena_stat.value = f"Точность: {state['ok']} / {state['all']}  |  🔥 Серия: {state['streak']}"
        if u == t["ans"]:
            arena_res.value = f"✦ Верно! Ответ: {t['ans']}"
            arena_res.color = "#10B981"
        else:
            arena_res.value = f"✕ Неверно ({u}). Правильно: {t['ans']}"
            arena_res.color = "#F43F5E"
        arena_log.value = t["log"]
        page.update()

    box_arena = ft.Container(arena_log, bgcolor="#151A25", padding=12, border_radius=12)

    arena_lvl.on_change = new_task
    new_task()

    view_arena = ft.Column(
        [
            ft.Text("Арена задач ЕГЭ №14", size=22, weight=ft.FontWeight.BOLD),
            arena_lvl,
            arena_stat,
            arena_q,
            arena_ans,
            ft.Row(
                [
                    ft.Button("⚡ Проверить", on_click=check_task, bgcolor="#7C3AED", color="#FFFFFF"),
                    ft.OutlinedButton("Новая задача →", on_click=new_task),
                ]
            ),
            arena_res,
        box_arena,
        ],
        spacing=12,
        visible=False,
    )

    def switch_tab(e):
        idx = e.control.selected_index
        view_studio.visible = idx == 0
        view_inf.visible = idx == 1
        view_arena.visible = idx == 2
        page.update()

    def toggle_theme(_):
        is_dark = page.theme_mode == ft.ThemeMode.DARK
        page.theme_mode = ft.ThemeMode.LIGHT if is_dark else ft.ThemeMode.DARK
        page.bgcolor = "#E4E8F0" if is_dark else "#0B0E14"
        page.appbar.bgcolor = "#CFD7E6" if is_dark else "#10141D"
        page.navigation_bar.bgcolor = "#D8DFEC" if is_dark else "#10141D"
        card_bg = "#EDF0F7" if is_dark else "#151A25"
        for box in (box_studio, box_inf, box_arena):
            box.bgcolor = card_bg
        page.update()

    page.appbar = ft.AppBar(
        title=ft.Text("✦ Калькулятор СС · ЕГЭ", weight=ft.FontWeight.BOLD),
        bgcolor="#10141D",
        actions=[ft.IconButton(ft.Icons.BRIGHTNESS_6, on_click=toggle_theme, tooltip="Сменить тему")],
    )

    page.navigation_bar = ft.NavigationBar(
        selected_index=0,
        on_change=switch_tab,
        destinations=[
            ft.NavigationBarDestination(icon=ft.Icons.CALCULATE, label="2–36"),
            ft.NavigationBarDestination(icon=ft.Icons.ALL_INCLUSIVE, label="2–∞"),
            ft.NavigationBarDestination(icon=ft.Icons.BOLT, label="Арена ЕГЭ"),
        ],
    )

    page.add(view_studio, view_inf, view_arena)


ft.run(main)
