import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np

from load_data import PROJECT, load_data


def percent_indifferent(rows):
    count = 0
    for row in rows:
        if row["indifferent"]:
            count += 1
    return count / len(rows) * 100


def by_group(rows, key):
    groups = {}
    for row in rows:
        value = row[key]
        if value not in groups:
            groups[value] = []
        groups[value].append(row)

    rates = {}
    for value in groups:
        rates[value] = percent_indifferent(groups[value])
    return rates


def make_answers(rows, heights):
    shifts = by_group(rows, "shift")
    colors = by_group(rows, "color")
    days = by_group(rows, "date")
    food = by_group(rows, "food")
    if "Не указан" in colors:
        del colors["Не указан"]
    best_color = max(colors, key=colors.get)

    total = 0
    count = 0
    for row in rows:
        total += row["activities"]
        if row["indifferent"]:
            count += 1
    average_activities = total / len(rows)
    average_height = sum(heights) / len(heights)
    lines = [
        f"Наблюдений в CSV: {len(rows)}",
        f"Отмечено Indifferent = true: {count}",
        f"Средняя высота над землёй: {average_height:.2f} фута ({len(heights)} измерения)",
        f"Доля наблюдений без реакции на человека: {percent_indifferent(rows):.2f}%",
        f"Чаще всего не реагировали белки с окрасом: {best_color} ({colors[best_color]:.2f}%)",
        "",
        "Доля наблюдений без реакции на человека по группам:",
        f"Первая смена (AM): {shifts['AM']:.2f}%",
        f"Вторая смена (PM): {shifts['PM']:.2f}%",
        f"Ела или искала еду: {food[True]:.2f}%",
        f"Еда или поиск еды не отмечены: {food[False]:.2f}%",
    ]
    lines.append(f"Разница AM и PM: {shifts['AM'] - shifts['PM']:.2f} п. п.")
    lines.append(f"Среднее число отмеченных занятий на наблюдение: {average_activities:.2f}")
    lines.append("")
    lines.append("Доля наблюдений без реакции на человека по дням:")
    for day in sorted(days):
        lines.append(f"{day:%d.%m.%Y}: {days[day]:.2f}%")
    peak = max(days, key=days.get)
    lines.append(f"Максимум за день: {peak:%d.%m.%Y} ({days[peak]:.2f}%)")
    for color in sorted(colors):
        lines.append(f"{color}: {colors[color]:.2f}%")
    return lines


def numpy_answers(rows, heights):
    heights = np.array(heights)
    average = heights.mean()
    above_average = heights[heights > average]

    coordinates = np.array([[row["x"], row["y"]] for row in rows])
    return [
        "",
        "NumPy",
        f"Форма массива числовых высот: {heights.shape}",
        f"Средняя высота в футах: {average:.2f}",
        f"Максимальная высота в футах: {heights.max():g}",
        f"Высот выше среднего: {len(above_average)}",
        f"Форма таблицы координат: {coordinates.shape}",
        "Первые три строки, оба столбца (долгота и широта):",
        str(coordinates[:3, :2]),
    ]


def by_date_chart(days):
    dates = sorted(days)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(dates, [days[day] for day in dates], marker="o")
    ax.set_title("Реакция белок на людей по дням")
    ax.set_xlabel("Дата наблюдения")
    ax.set_ylabel("Без реакции на человека, %")
    ax.set_xticks(dates)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m"))
    ax.set_ylim(0, 100)
    ax.grid(axis="y", alpha=0.3)
    fig.autofmt_xdate()
    fig.savefig(PROJECT / "charts/by_date.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def by_color_chart(colors):
    names = {"Gray": "Серый", "Cinnamon": "Рыжеватый", "Black": "Чёрный"}
    fig, ax = plt.subplots()
    bars = ax.bar(list(names.values()), [colors[key] for key in names])
    ax.bar_label(bars, fmt="%.1f%%")
    ax.set_title("Реакция белок на людей в зависимости от окраса")
    ax.set_xlabel("Основной окрас")
    ax.set_ylabel("Без реакции на человека, %")
    ax.set_ylim(0, 100)
    fig.savefig(PROJECT / "charts/by_color.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def height_chart(heights):
    fig, ax = plt.subplots()
    ax.hist(heights, bins=10, edgecolor="white")
    ax.set_title("На какой высоте замечали белок")
    ax.set_xlabel("Высота над землёй, футы")
    ax.set_ylabel("Число наблюдений")
    fig.savefig(PROJECT / "charts/heights.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def coordinates_chart(rows):
    indifferent = [row for row in rows if row["indifferent"]]
    other = [row for row in rows if not row["indifferent"]]
    fig, ax = plt.subplots(figsize=(6, 6))
    for group, label in [(other, "Остальные наблюдения"), (indifferent, "Нет реакции на человека")]:
        ax.scatter(
            [row["x"] for row in group],
            [row["y"] for row in group],
            s=8,
            alpha=0.5,
            label=label,
        )
    ax.set_title("Места наблюдений и реакция белок на людей")
    ax.set_xlabel("Долгота, °")
    ax.set_ylabel("Широта, °")
    ax.ticklabel_format(useOffset=False)
    ax.legend()
    fig.savefig(PROJECT / "charts/coordinates.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def main():
    rows = load_data()
    heights = [row["height"] for row in rows if row["height"] is not None]
    lines = make_answers(rows, heights) + numpy_answers(rows, heights)
    answers = "\n".join(lines) + "\n"
    print(answers, end="")
    results = PROJECT / "results"
    results.mkdir(exist_ok=True)
    (results / "answers.txt").write_text(answers, encoding="utf-8")

    (PROJECT / "charts").mkdir(exist_ok=True)
    by_date_chart(by_group(rows, "date"))
    by_color_chart(by_group(rows, "color"))
    height_chart(heights)
    coordinates_chart(rows)


if __name__ == "__main__":
    main()