#!/usr/bin/env python3
"""Запись о выпуске в «Историю обновлений» сайта (index.html) — для выпуска по расписанию на GitHub Actions.

    python3 site_history.py index.html <версия> <файл с описанием выпуска> <ДД.ММ.ГГГГ>

То же, что `scripts/update_site.py … --server-only`: кнопки «Скачать» и счётчик не трогаются, пункты — из описания
выпуска. Запись о версии уже есть — файл не меняется.
"""
import json
import re
import sys

DOWNLOAD = "1.1.15"
JARGON = re.compile(r"\.swift|Codex|Claude|SQL|миграц|\bAPI\b|Debug|TestRelease|\bEOF\b|AVAudioFile|\bWAL\b|VACUUM|"
                    r"манифест|ветки|Beatgrid анализ|NOT \(|\d+/\d+\.?$", re.I)


def items(notes):
    out = []
    for line in notes.splitlines():
        line = line.strip()
        if not line.startswith("- "):
            continue
        text = line[2:].strip().replace("`", "").replace("**", "")
        if re.search(r"\b(тест|тесты|регрессионн)", text, re.I) or JARGON.search(text):
            continue
        out.append(text if len(text) <= 230 else text[:227].rsplit(" ", 1)[0] + "…")
    return out[:7]


def updated(html, version, notes, date):
    assert "114249043" in html, "на сайте нет счётчика Метрики"
    assert "releases/download/v%s/DONSKIKH-Media-Player.dmg" % DOWNLOAD in html, "на сайте нет ссылки на образ"
    assert html.count("var HISTORY = [") == 1, "не найдено HISTORY"
    if '["%s",' % version in html:
        return html
    points = items(notes)
    assert points, "в описании выпуска нет пунктов"
    points.append("Обновление приходит прямо в плеер подтверждённым донам. Скачать с сайта можно " + DOWNLOAD +
                  " — дальше она обновится сама.")
    entry = json.dumps([version, date, points], ensure_ascii=False, separators=(",", ":"))
    html = html.replace("var HISTORY = [", "var HISTORY = [" + entry + ",", 1)
    line = re.search(r"^var HISTORY = (\[.*\]);\s*$", html, re.M)
    assert line and json.loads(line.group(1))[0][0] == version, "история повреждена"
    return html


if __name__ == "__main__":
    path, version, notes, date = sys.argv[1:]
    html = open(path, encoding="utf-8", newline="").read()
    new = updated(html, version, open(notes, encoding="utf-8").read(), date)
    if new != html:
        open(path, "w", encoding="utf-8", newline="").write(new)
    print("история: добавлена запись" if new != html else "история: запись уже есть")
