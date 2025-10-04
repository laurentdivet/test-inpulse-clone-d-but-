#!/usr/bin/env python3
import curses
import time
import os
import re
from datetime import datetime

LOG_DIR = "logs"
NIGHTLY_LOG = os.path.join(LOG_DIR, "pipeline_nightly.log")
HOURLY_LOG = os.path.join(LOG_DIR, "pipeline_hourly.log")


def tail(file, n=20):
    """Retourne les n dernières lignes d'un fichier"""
    try:
        with open(file, "r") as f:
            lines = f.readlines()
            return lines[-n:] if len(lines) > n else lines
    except FileNotFoundError:
        return [f"⚠️ Aucun fichier {os.path.basename(file)} trouvé.\n"]


def get_status(logfile):
    """Analyse le dernier run dans un log et retourne (status, heure)"""
    if not os.path.exists(logfile):
        return ("❌ Aucun log", "-")

    with open(logfile, "r") as f:
        lines = f.readlines()

    if not lines:
        return ("❌ Vide", "-")

    last_line = lines[-1].strip()

    # Détection statut
    if "terminé avec succès" in last_line or "✅" in last_line:
        status = "✅ OK"
    elif "❌" in last_line or "erreur" in last_line.lower():
        status = "❌ FAIL"
    else:
        status = "⏳ En cours"

    # Extraire l'heure du dernier timestamp s'il existe
    timestamp = "-"
    for line in reversed(lines):
        match = re.search(r"\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\]", line)
        if match:
            timestamp = match.group(1)
            break

    return (status, timestamp)


def draw_screen(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)

    while True:
        stdscr.clear()
        max_y, max_x = stdscr.getmaxyx()

        # Statuts pipeline
        nightly_status, nightly_time = get_status(NIGHTLY_LOG)
        hourly_status, hourly_time = get_status(HOURLY_LOG)

        stdscr.addstr(0, 0, "📊 Monitor Pipeline Inpulse-AI Clone", curses.A_BOLD)
        stdscr.addstr(1, 0, f"🌙 Dernier nightly : {nightly_status} (à {nightly_time})")
        stdscr.addstr(2, 0, f"⏱️ Dernier hourly  : {hourly_status} (à {hourly_time})")

        # Section nightly
        stdscr.addstr(4, 0, "===== pipeline_nightly.log =====", curses.A_UNDERLINE)
        for idx, line in enumerate(tail(NIGHTLY_LOG, 10)):
            if 5 + idx < max_y:
                stdscr.addstr(5 + idx, 0, line.strip()[:max_x - 1])

        # Section hourly
        offset = 17
        if offset < max_y:
            stdscr.addstr(offset, 0, "===== pipeline_hourly.log =====", curses.A_UNDERLINE)
        for idx, line in enumerate(tail(HOURLY_LOG, 10)):
            if offset + 1 + idx < max_y:
                stdscr.addstr(offset + 1 + idx, 0, line.strip()[:max_x - 1])

        if max_y - 1 > 0:
            stdscr.addstr(max_y - 1, 0, "👉 Ctrl+C pour quitter")

        stdscr.refresh()
        time.sleep(2)


def main():
    curses.wrapper(draw_screen)


if __name__ == "__main__":
    main()
