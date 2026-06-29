#!/usr/bin/env python3
"""Generate decision matrix PDF for Jasper template delivery options."""

from fpdf import FPDF


class DocPDF(FPDF):
    def footer(self):
        self.set_y(-15)
        self.set_font("DejaVu", "", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 10, f"Страница {self.page_no()}", align="C")


def heading(pdf, text, level=1):
    sizes = {1: 15, 2: 12, 3: 10}
    pdf.set_font("DejaVu", "B", sizes.get(level, 10))
    pdf.set_text_color(20, 20, 20)
    pdf.ln(4 if level > 1 else 5)
    pdf.multi_cell(0, 6, text)
    pdf.ln(1)


def para(pdf, text, bold=False):
    pdf.set_font("DejaVu", "B" if bold else "", 9)
    pdf.set_text_color(30, 30, 30)
    pdf.multi_cell(0, 5, text)
    pdf.ln(1)


def bullet(pdf, text):
    pdf.set_font("DejaVu", "", 9)
    pdf.cell(5, 5, "•")
    pdf.multi_cell(0, 5, text)
    pdf.ln(0.3)


def table(pdf, headers, rows, widths):
    headers = [s(h) for h in headers]
    rows = [[s(c) for c in row] for row in rows]
    pdf.set_font("DejaVu", "B", 7)
    pdf.set_fill_color(230, 230, 230)
    for i, h in enumerate(headers):
        pdf.cell(widths[i], 6, h, border=1, fill=True)
    pdf.ln()

    pdf.set_font("DejaVu", "", 7)
    for row in rows:
        x0, y0 = pdf.get_x(), pdf.get_y()
        heights = []
        for i, cell in enumerate(row):
            pdf.set_xy(x0 + sum(widths[:i]), y0)
            lines = pdf.multi_cell(widths[i], 4, cell, border=0, dry_run=True, output="LINES")
            heights.append(len(lines) * 4)
        row_h = max(max(heights, default=4), 6)
        for i, cell in enumerate(row):
            pdf.set_xy(x0 + sum(widths[:i]), y0)
            pdf.rect(x0 + sum(widths[:i]), y0, widths[i], row_h)
            pdf.multi_cell(widths[i], 4, cell, border=0)
        pdf.set_xy(x0, y0 + row_h)
    pdf.ln(2)


def s(text: str) -> str:
    return (
        text.replace("🟢", "[+]")
        .replace("🟡", "[~]")
        .replace("🔴", "[-]")
        .replace("⚪", "[o]")
    )


def build(output_path: str):
    pdf = DocPDF()
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.add_font("DejaVu", "", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    pdf.add_font("DejaVu", "B", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    pdf.add_page()

    w = pdf.w - pdf.l_margin - pdf.r_margin

    heading(pdf, "Decision Matrix: доставка Jasper-шаблонов в K8s", 1)
    para(
        pdf,
        "Контекст: 9 подов (3 ноды × 3), каждая пода — своё локальное хранилище, "
        "межподовый volume запрещён, NFS запрещён, S3 — source of truth.",
    )
    para(pdf, "Шкала: [+] хорошо · [~] приемлемо · [-] слабо · [o] нейтрально", bold=True)

    heading(pdf, "1. Сводная матрица", 2)
    table(
        pdf,
        ["Критерий", "A Init→S3", "B Redis", "C Kafka", "D HTTP", "E Образ", "F PVC+src"],
        [
            ["S3 при rollout 9 подов", "🔴 ~18N", "🟢 ~1-2", "🟢 ~1-2", "🟢 ~1-3", "🟢 0", "🟡 0-18N*"],
            ["S3 при restart поды", "🔴 повтор", "🟢 0**", "🟢 0**", "🟢 0**", "🟢 0", "🟢 0"],
            ["Изоляция подов", "🟢", "🟢", "🟢", "🟢", "🟢", "🟢"],
            ["Операционная сложность", "🟢 низкая", "🟡 средняя", "🔴 высокая", "🟡 средняя", "🟢 низкая", "🟡 средняя"],
            ["Параллельная отдача 9 подам", "🟢 S3 scale", "🔴 1 thread", "🟡 partitions", "🟢 HTTP LB", "🟢 образ", "🟡 от источника"],
            ["Latency старта", "🟡 S3 RTT", "🟡 Redis LAN", "🟡 Kafka LAN", "🟢 HTTP LAN", "🟢 локально", "🟢 PVC warm"],
            ["Атомарность набора", "🟢 1 tar", "🟡 manifest", "🟡 manifest", "🟢 bundle ver", "🟢 tag", "🟢 .version"],
            ["Шаблоны 100+ MB", "🟢", "🟡 RAM", "🟡 msg limit", "🟢 disk", "🟡 образ", "🟢"],
            ["Audit / история", "⚪ S3 ver", "🔴 overwrite", "🟢 log", "🔴", "🔴 git/img", "⚪"],
            ["Новая инфраструктура", "⚪", "🟡 Redis", "🟡 Kafka***", "🟡 +1 svc", "⚪ CI", "⚪ PVC"],
            ["Fallback", "🟢 S3", "🟡 S3 init", "🟡 S3 init", "🔴 SPOF", "🟢 образ", "🟢 PVC+S3"],
            ["Частые обновления", "🟢", "🟢", "🟢", "🟢", "🔴 rebuild", "🟢"],
        ],
        [36, 22, 22, 22, 22, 22, 22],
    )
    para(pdf, "* F: 0 S3 если PVC заполнен и version не менялся.")
    para(pdf, "** B/C/D: 0 S3 при restart, если init skip по .version на PVC.")
    para(pdf, "*** C: нейтрально, если Kafka уже есть в проде.")

    heading(pdf, "2. Матрица по инфраструктурному контексту", 2)
    table(
        pdf,
        ["Если уже есть…", "1-й выбор", "Почему"],
        [
            ["Только S3 + K8s", "A → F+B", "Минимум компонентов; PVC снимает S3 при restart"],
            ["Redis", "B + F", "Простой sync-worker, init читает bundle"],
            ["Kafka", "C + F", "Durability, audit; без Redis"],
            ["Зрелый CI/CD", "E", "Нулевой runtime S3"],
            ["Жёсткие лимиты S3 API", "B, C, D, E", "S3 только у одного writer"],
        ],
        [40, 35, w - 75],
    )

    heading(pdf, "3. Матрица рисков", 2)
    table(
        pdf,
        ["Риск", "A", "B Redis", "C Kafka", "D HTTP", "E Образ"],
        [
            ["Thundering herd rollout", "🔴 9×S3", "🔴 9×GET, 1 thread", "🟡 9 consumers", "🟡 9×HTTP", "🟢"],
            ["Частично обновлённый набор", "🟢 tar", "🟡 порядок SET", "🟡 compaction lag", "🟢 bundle ver", "🟢 tag"],
            ["Потеря кэша", "🟢 S3", "🟡 sync restore", "🟡 sync restore", "🔴 SPOF", "🟢 образ"],
            ["Redis main thread block", "⚪", "🔴 big SET/GET", "⚪", "⚪", "⚪"],
            ["Лимит размера", "⚪", "🟡 ~512MB/key", "🔴 1MB default", "🟢", "🟢"],
        ],
        [42, 18, 28, 28, 28, 28],
    )

    heading(pdf, "4. Рекомендации по сценариям", 2)
    table(
        pdf,
        ["Сценарий", "1-й выбор", "2-й выбор", "Не брать"],
        [
            ["Шаблоны редко меняются", "E образ", "B Redis", "C только ради шаблонов"],
            ["Шаблоны часто меняются", "B Redis", "C Kafka", "E образ"],
            ["Redis есть, bundle < 50MB", "B + F", "D HTTP", "A без PVC"],
            ["Kafka есть, нужен audit", "C + F", "B", "A"],
            ["Нельзя Redis/Kafka", "D + F", "A + tar", "hostPath"],
            ["Минимум компонентов", "A → E", "—", "C"],
            ["Rollout 9 pod, bundle 5-20MB", "E, D, A", "C", "B без replica"],
        ],
        [38, 32, 32, w - 102],
    )

    heading(pdf, "5. Комбинированные паттерны", 2)
    table(
        pdf,
        ["Паттерн", "Состав", "Эффект"],
        [
            ["B′", "Redis + sync + StatefulSet/PVC + init skip", "S3 ≈ 0 при restart"],
            ["B″", "B′ + Redis read replica", "Снимает single-thread GET bottleneck"],
            ["C′", "Kafka + 1 partition + bundle:vN + PVC", "Atomic switch + durable cache"],
            ["Hybrid", "E baseline + B hot-update", "Образ + быстрые патчи без rebuild"],
        ],
        [22, 68, w - 90],
    )

    heading(pdf, "6. Quick score (max 5)", 2)
    table(
        pdf,
        ["Вариант", "Простота", "S3 economy", "Rollout 9 pod", "Ops fit", "Σ"],
        [
            ["A Init→S3", "5", "1", "3", "4", "13"],
            ["B Redis", "3", "5", "2", "4", "14"],
            ["C Kafka", "2", "5", "3", "3-4*", "13-14"],
            ["D HTTP cache", "3", "4", "4", "3", "14"],
            ["E Образ", "4", "5", "5", "5", "19"],
            ["F (надстройка)", "3", "+2", "+2", "4", "надстройка"],
        ],
        [35, 22, 28, 32, 25, 20],
    )

    heading(pdf, "7. Итоговая рекомендация", 2)
    para(pdf, "Default: B (Redis + sync-worker) + F (PVC + version skip)", bold=True)
    bullet(pdf, "Если Kafka уже в проде: C + F")
    bullet(pdf, "Если шаблоны стабильны: E (CI → образ)")
    bullet(pdf, "Избегать: A без PVC; Kafka только ради шаблонов")
    pdf.ln(2)
    para(
        pdf,
        "Redis однопоточен для команд на одном инстансе — при rollout 9 подов GET bundle "
        "идут через очередь main thread. Mitigation: read replica, сжатие tar.zst, PVC skip.",
        bold=True,
    )

    pdf.output(output_path)
    print(f"Saved: {output_path}")


if __name__ == "__main__":
    build("/workspace/target-rendering/decision-matrix.pdf")
