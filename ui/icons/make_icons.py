"""Generate the Agent Lab web-chat icon set (proposed 2026-12-01).

One style for every icon: a 20x20 rounded tile in a soft tint with a 1.6px rounded line glyph
in the matching tone. Tones: brand (roles, sections, metrics, neutral events), slate (files and
waiting states), and status tones for done, failed, warning and attention. Run this file to
rewrite the SVGs next to it; the SVGs are committed so the launcher needs no build step.
"""
from pathlib import Path

TONES = {  # tile fill, glyph stroke
    "brand": ("#EEF2FF", "#4F46E5"), "slate": ("#F1F5F9", "#475569"), "success": ("#DCFCE7", "#15803D"),
    "danger": ("#FEE2E2", "#B91C1C"), "warning": ("#FEF3C7", "#B45309"), "info": ("#E0F2FE", "#0369A1"),
}
DOC = '<path d="M6.5 4.5H11.5L14 7V15.5H6.5Z"/><path d="M11.5 4.5V7H14"/>'
CLOCK = '<circle cx="10" cy="10" r="5.2"/><path d="M10 7.2V10L12 11.4"/>'
CYCLE = ('<path d="M14.6 9A4.8 4.8 0 0 0 6 7.4"/><path d="M5.8 5L6 7.4L8.4 7.2"/>'
         '<path d="M5.4 11A4.8 4.8 0 0 0 14 12.6"/><path d="M14.2 15L14 12.6L11.6 12.8"/>')
BUBBLE = '<path d="M5 6.6A2 2 0 0 1 7 4.6H13A2 2 0 0 1 15 6.6V11A2 2 0 0 1 13 13H9.6L6.8 15.2V13A2 2 0 0 1 5 11Z"/>'
LINK = ('<path d="M8.6 11.4L11.4 8.6"/><path d="M9.2 6.6L10.4 5.4A2.6 2.6 0 0 1 14.1 9.1L12.9 10.3"/>'
        '<path d="M10.8 13.4L9.6 14.6A2.6 2.6 0 0 1 5.9 10.9L7.1 9.7"/>')
VERDICT = ('<path d="M10 4.6L14.6 6.4V9.8C14.6 12.6 12.6 14.4 10 15.4C7.4 14.4 5.4 12.6 5.4 9.8V6.4Z"/>'
           '<path d="M8 10L9.5 11.5L12.2 8.7"/>')
GLYPHS = {
    # roles
    "coordinator": ("brand", '<path d="M10 10L5.6 6.2M10 10L14.4 6.2M10 10V14.6"/><circle cx="10" cy="10" r="1.7"/>'
                              '<circle cx="5.4" cy="5.9" r="1.3"/><circle cx="14.6" cy="5.9" r="1.3"/><circle cx="10" cy="15" r="1.3"/>'),
    "coder": ("brand", '<path d="M7.5 6.5L4.5 10L7.5 13.5"/><path d="M12.5 6.5L15.5 10L12.5 13.5"/><path d="M11 5.5L9 14.5"/>'),
    "writer": ("brand", '<path d="M5 15L5.6 12.4L12.8 5.2A1.4 1.4 0 0 1 14.8 7.2L7.6 14.4Z"/><path d="M11.4 6.6L13.4 8.6"/>'),
    "editor": ("brand", '<rect x="5.5" y="4.5" width="9" height="11" rx="1.5"/><path d="M7.8 10.2L9.4 11.8L12.4 8.6"/>'),
    "researcher": ("brand", '<path d="M10 6.5C8.6 5.4 6.6 5 4.8 5.2V14.2C6.6 14 8.6 14.4 10 15.5C11.4 14.4 13.4 14 15.2 14.2V5.2'
                            'C13.4 5 11.4 5.4 10 6.5Z"/><path d="M10 6.5V15.5"/>'),
    "integrator": ("brand", LINK),
    "human": ("brand", '<circle cx="10" cy="7.6" r="2.4"/><path d="M5.5 15C6.1 12.4 7.9 11.2 10 11.2S13.9 12.4 14.5 15"/>'),
    "agent": ("brand", '<rect x="5.5" y="7" width="9" height="7.5" rx="2"/><path d="M10 4.8V7"/>'
                       '<circle cx="8.3" cy="10.6" r=".5"/><circle cx="11.7" cy="10.6" r=".5"/>'),
    # files
    "file-code": ("slate", DOC + '<path d="M8.6 10.2L7.6 11.6L8.6 13"/><path d="M11.9 10.2L12.9 11.6L11.9 13"/>'),
    "file-text": ("slate", DOC + '<path d="M8.2 10H12.3M8.2 12.3H12.3"/>'),
    "file-web": ("slate", DOC + '<circle cx="10.25" cy="11.8" r="2.1"/><path d="M8.15 11.8H12.35"/>'
                                '<path d="M10.25 9.7C9.5 10.9 9.5 12.7 10.25 13.9C11 12.7 11 10.9 10.25 9.7Z"/>'),
    "file-table": ("slate", DOC + '<rect x="8" y="9.6" width="4.5" height="4.2"/><path d="M8 11.7H12.5M10.25 9.6V13.8"/>'),
    "file-data": ("slate", DOC + '<path d="M9.2 9.6C8.4 9.6 8.4 10.1 8.4 10.6V11.1C8.4 11.5 8.1 11.7 7.7 11.7C8.1 11.7 8.4 11.9 8.4 12.3'
                                 'V12.8C8.4 13.3 8.4 13.8 9.2 13.8"/><path d="M11.3 9.6C12.1 9.6 12.1 10.1 12.1 10.6V11.1C12.1 11.5'
                                 ' 12.4 11.7 12.8 11.7C12.4 11.7 12.1 11.9 12.1 12.3V12.8C12.1 13.3 12.1 13.8 11.3 13.8"/>'),
    "file-config": ("slate", DOC + '<circle cx="10.25" cy="11.8" r="1.1"/><path d="M10.25 9.7V10.3M10.25 13.3V13.9M8.15 11.8H8.75'
                                   'M11.75 11.8H12.35"/>'),
    "file": ("slate", DOC + '<path d="M8.2 11.4H12.3"/>'),
    # states
    "review": ("info", '<circle cx="9" cy="9" r="3.6"/><path d="M11.6 11.6L14.8 14.8"/>'),
    "done": ("success", '<circle cx="10" cy="10" r="5.2"/><path d="M7.6 10.2L9.3 11.9L12.6 8.4"/>'),
    "failed": ("danger", '<circle cx="10" cy="10" r="5.2"/><path d="M8 8L12 12M12 8L8 12"/>'),
    "running": ("brand", CYCLE),
    "pending": ("slate", CLOCK),
    "question": ("info", BUBBLE + '<path d="M8.7 7.3A1.35 1.35 0 1 1 10.6 8.6C10.2 8.8 10 9.1 10 9.5"/><circle cx="10" cy="11.1" r=".45"/>'),
    "network": ("warning", '<path d="M11 4.5L6.5 11H10L9 15.5L13.5 9H10Z"/>'),
    "paused": ("slate", '<circle cx="10" cy="10" r="5.2"/><path d="M8.6 7.8V12.2M11.4 7.8V12.2"/>'),
    "cancelled": ("slate", '<circle cx="10" cy="10" r="5.2"/><path d="M6.4 13.6L13.6 6.4"/>'),
    "lock": ("warning", '<rect x="6" y="9.2" width="8" height="6" rx="1.4"/><path d="M7.8 9.2V7.6A2.2 2.2 0 0 1 12.2 7.6V9.2"/>'),
    # metrics
    "requests": ("brand", '<path d="M4.8 9.6L15.2 5L11 15.2L9.4 11Z"/><path d="M9.4 11L15.2 5"/>'),
    "time": ("brand", CLOCK),
    "tasks": ("brand", '<path d="M10 4.8L15.2 7.4L10 10L4.8 7.4Z"/><path d="M4.8 10.2L10 12.8L15.2 10.2"/><path d="M4.8 12.9L10 15.5L15.2 12.9"/>'),
    # events
    "start": ("brand", '<path d="M7.5 5.8L14 10L7.5 14.2Z"/>'),
    "delegate": ("brand", '<path d="M11 5H15V9"/><path d="M15 5L9.5 10.5"/><path d="M13 11.5V14.5A.8.8 0 0 1 12.2 15.3H5.8A.8.8 0 0 1 5 14.5'
                          'V8A.8.8 0 0 1 5.8 7.2H8.8"/>'),
    "submit": ("brand", '<path d="M4.8 11L6.4 5.8H13.6L15.2 11V14.6H4.8Z"/><path d="M4.8 11H8L9 12.6H11L12 11H15.2"/>'),
    "verdict": ("success", VERDICT),
    "answer": ("info", BUBBLE + '<path d="M7.6 7.4H12.4M7.6 9.9H11"/>'),
    "alert": ("danger", '<path d="M10 4.8L15.6 14.6H4.4Z"/><path d="M10 8.6V11.3"/><circle cx="10" cy="12.9" r=".45"/>'),
    "cut": ("warning", '<circle cx="6.6" cy="13.2" r="1.6"/><circle cx="13.4" cy="13.2" r="1.6"/><path d="M7.8 12L13.6 5.2M12.2 12L6.4 5.2"/>'),
    "resend": ("warning", CYCLE),
    "finish": ("success", '<path d="M6 15.5V4.8"/><path d="M6 5H13.8L12.2 7.6L13.8 10.2H6"/>'),
    "swap": ("brand", '<path d="M5 7.5H14L11.8 5.3"/><path d="M15 12.5H6L8.2 14.7"/>'),
    "hourglass": ("slate", '<path d="M6.5 4.8H13.5M6.5 15.2H13.5"/><path d="M7.2 4.8C7.2 8 10 8.6 10 10C10 11.4 7.2 12 7.2 15.2'
                           'M12.8 4.8C12.8 8 10 8.6 10 10C10 11.4 12.8 12 12.8 15.2"/>'),
    "waive": ("slate", VERDICT),
    # sections
    "folder": ("brand", '<path d="M4.6 6.4A1 1 0 0 1 5.6 5.4H8.4L9.8 6.8H14.4A1 1 0 0 1 15.4 7.8V13.6A1 1 0 0 1 14.4 14.6H5.6'
                        'A1 1 0 0 1 4.6 13.6Z"/>'),
    "log": ("brand", '<path d="M8 6.5H15M8 10H15M8 13.5H15"/><circle cx="5.6" cy="6.5" r=".45"/><circle cx="5.6" cy="10" r=".45"/>'
                     '<circle cx="5.6" cy="13.5" r=".45"/>'),
    "chat": ("info", BUBBLE + '<path d="M7.6 7.4H12.4M7.6 9.9H11"/>'),
    "export": ("brand", '<path d="M4.8 7.2L10 4.8L15.2 7.2V12.8L10 15.2L4.8 12.8Z"/><path d="M4.8 7.2L10 9.6L15.2 7.2M10 9.6V15.2"/>'),
    "pulse": ("brand", '<path d="M4.4 10H7L8.6 6.4L11.2 13.8L12.8 10H15.6"/>'),
    "compass": ("brand", '<circle cx="10" cy="10" r="5.2"/><path d="M12.2 7.8L11 11L7.8 12.2L9 9Z"/>'),
    "link": ("brand", LINK),
    "tip": ("warning", '<path d="M8 12.6C6.6 11.7 5.8 10.4 5.8 8.8A4.2 4.2 0 0 1 14.2 8.8C14.2 10.4 13.4 11.7 12 12.6V13.8H8Z"/>'
                       '<path d="M8.4 15.6H11.6"/>'),
}


def svg(tone, glyph):
    fill, stroke = TONES[tone]
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20">'
            f'<rect width="20" height="20" rx="5" fill="{fill}"/>'
            f'<g fill="none" stroke="{stroke}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{glyph}</g>'
            '</svg>\n')


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    for name, (tone, glyph) in GLYPHS.items():
        (here / f"{name}.svg").write_text(svg(tone, glyph))
    print(f"{len(GLYPHS)} icons written")
