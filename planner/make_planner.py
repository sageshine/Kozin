#!/usr/bin/env python3
"""2027 다이어리 — 굿노트용 링크 PDF 생성기.

쓰는 법:  python3 make_planner.py <글꼴 폴더> <출력.pdf>
글꼴 폴더에는 NanumGothic-Regular/Bold/ExtraBold.ttf 가 있어야 한다.
"""
import calendar
import datetime as dt
import sys

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

YEAR = 2027
W, H = 595.28, 841.89                 # A4 세로
L, R, TOP, BOT = 40, 553, 800, 40     # 본문 영역 (오른쪽 끝은 탭 자리)
CW = R - L
INK, SUB, LINE = HexColor('#222222'), HexColor('#777777'), HexColor('#CFCBC2')
SOFT, PAPER, ACC = HexColor('#EEEBE3'), HexColor('#FCFBF8'), HexColor('#2F5D4A')
WHITE = HexColor('#FFFFFF')
DOW = '월화수목금토일'
RG, BD, XB = 'NG', 'NG-B', 'NG-XB'


def sw(t, f, s):
    return pdfmetrics.stringWidth(t, f, s)


class Planner:
    def __init__(self, fontdir, out):
        for name, w in ((RG, 'Regular'), (BD, 'Bold'), (XB, 'ExtraBold')):
            pdfmetrics.registerFont(TTFont(name, f'{fontdir}/NanumGothic-{w}.ttf'))
        self.c = canvas.Canvas(out, pagesize=(W, H))
        self.c.setTitle(f'{YEAR} 다이어리')
        self.c.setAuthor('')
        first = dt.date(YEAR, 1, 1)
        self.w0 = first - dt.timedelta(days=first.weekday())          # 1주의 월요일
        last = dt.date(YEAR, 12, 31)
        self.nweeks = ((last - self.w0).days // 7) + 1

    # ---------- 공통 ----------
    def week_of(self, d):
        return (d - self.w0).days // 7 + 1

    def text(self, x, y, t, f=RG, s=10, col=INK, align='l'):
        c = self.c
        c.setFont(f, s)
        c.setFillColor(col)
        {'l': c.drawString, 'r': c.drawRightString, 'c': c.drawCentredString}[align](x, y, t)

    def hline(self, x1, x2, y, col=LINE, w=0.6):
        self.c.setStrokeColor(col)
        self.c.setLineWidth(w)
        self.c.line(x1, y, x2, y)

    def box(self, x, y, w, h, col=LINE, lw=0.6, fill=None, r=0):
        c = self.c
        c.setStrokeColor(col)
        c.setLineWidth(lw)
        if fill is not None:
            c.setFillColor(fill)
        if r:
            c.roundRect(x, y, w, h, r, stroke=1, fill=fill is not None)
        else:
            c.rect(x, y, w, h, stroke=1, fill=fill is not None)

    def link(self, dest, x1, y1, x2, y2):
        self.c.linkRect('', dest, (x1, y1, x2, y2), relative=0, thickness=0)

    def start(self, dest, month=None, goals=False):
        """새 쪽: 바탕, 오른쪽 탭, 책갈피."""
        c = self.c
        c.setFillColor(PAPER)
        c.rect(0, 0, W, H, stroke=0, fill=1)
        c.bookmarkPage(dest)
        th, tx = 58, 567
        for i in range(13):
            y2 = H - 30 - i * th
            y1 = y2 - th + 3
            on = (i == 0 and goals) or (i > 0 and i == month)
            c.setFillColor(INK if on else SOFT)
            c.roundRect(tx, y1, W - tx + 6, y2 - y1, 5, stroke=0, fill=1)
            self.text(tx + 14, (y1 + y2) / 2 - 3.5, '목표' if i == 0 else str(i), BD, 8 if i == 0 else 10,
                      WHITE if on else SUB, 'c')
            self.link('goals' if i == 0 else f'm{i}', tx, y1, W, y2)

    def header(self, title, sub='', chips=()):
        self.text(L, TOP - 14, title, XB, 22)
        if sub:
            self.text(L + sw(title, XB, 22) + 10, TOP - 14, sub, RG, 11, SUB)
        x = R
        for label, dest in reversed(chips):
            w = sw(label, BD, 9) + 18
            x -= w
            self.box(x, TOP - 20, w, 22, LINE, 0.6, WHITE if dest else None, 11)
            self.text(x + w / 2, TOP - 12.5, label, BD, 9, INK if dest else LINE, 'c')
            if dest:
                self.link(dest, x, TOP - 20, x + w, TOP + 2)
            x -= 6
        self.hline(L, R, TOP - 30, INK, 1)

    def field(self, x, y, w, label, hint=''):
        """라벨과 그 아래 쓰는 줄. y는 라벨 글자의 기준선."""
        self.text(x, y, label, BD, 8.5, INK)
        if hint:
            self.text(x + sw(label, BD, 8.5) + 6, y, hint, RG, 8, SUB)
        self.hline(x, x + w, y - 24)

    # ---------- 표지 ----------
    def cover(self):
        c = self.c
        self.start('cover')
        self.text(L + 10, 560, str(YEAR), XB, 110)
        self.text(L + 16, 520, '다이어리', BD, 24)
        cols = [ACC, ACC, HexColor('#9DB5AA'), ACC, LINE, ACC, ACC]
        for i, col in enumerate(cols):
            c.setFillColor(col)
            c.roundRect(L + 16 + i * 22, 478, 16, 16, 3, stroke=0, fill=1)
        y = 300
        self.text(L + 16, y, '쓰는 법', BD, 12)
        self.hline(L + 16, R - 20, y - 10, INK, 1)
        rows = [
            ('1', '목표 쪽에 목표를 적습니다. 3개까지, 하나면 더 좋습니다.', 'goals'),
            ('2', '날마다 주간 쪽을 펴서 표시합니다. 10초면 됩니다.', 'w1'),
            ('3', '일기는 쓰고 싶은 날만 씁니다. 달력의 날짜를 누르면 그날 쪽이 열립니다.', 'year'),
            ('4', '일요일에 주간 쪽 아래 세 칸을 채웁니다. 5분이면 됩니다.', None),
        ]
        for i, (n, t, dest) in enumerate(rows):
            yy = y - 34 - i * 28
            self.text(L + 16, yy, n, XB, 11)
            self.text(L + 36, yy, t, RG, 10.5)
            if dest:
                self.link(dest, L + 16, yy - 8, R - 20, yy + 14)
        self.text(L + 16, 100, '오른쪽 탭을 누르면 목표와 각 달로 넘어갑니다. 굿노트에서는 읽기 모드에서 링크가 눌립니다.', RG, 8.5, SUB)
        c.showPage()

    # ---------- 목표 ----------
    def goals(self):
        c = self.c
        self.start('goals', goals=True)
        self.header(f'{YEAR}년 목표', '3개까지', (('연간 달력', 'year'), ('1주', 'w1')))
        y = TOP - 58
        bh = 196
        for n in range(1, 4):
            top = y - (n - 1) * (bh + 12)
            self.box(L, top - bh, CW, bh, LINE, 0.6, WHITE, 8)
            self.text(L + 14, top - 26, str(n), XB, 20)
            fx, fw = L + 44, CW - 58
            self.field(fx, top - 20, fw, f'{YEAR}년 끝에 되어 있고 싶은 모습')
            self.field(fx, top - 56, fw, '왜 하고 싶은가', '그만두고 싶은 날 다시 읽을 문장')
            half = (fw - 16) / 2
            self.field(fx, top - 92, half, '평소 행동', '결과 말고 하루치 행동으로')
            self.field(fx + half + 16, top - 92, half, '최소 행동', '아픈 날에도 2분 안에')
            self.field(fx, top - 128, fw, '언제 · 어디서', '시각 말고, 이미 날마다 하는 일 뒤에 붙입니다')
            self.text(fx, top - 172, '나는', RG, 9, SUB)
            self.hline(fx + 22, fx + 180, top - 174)
            self.text(fx + 184, top - 172, '뒤에', RG, 9, SUB)
            self.hline(fx + 206, fx + fw - 44, top - 174)
            self.text(fx + fw, top - 172, '을(를) 한다.', RG, 9, SUB, 'r')
        y2 = y - 3 * (bh + 12) - 8
        self.text(L, y2, '약속', BD, 11)
        for i, t in enumerate((
                '한 번 빠지는 것은 괜찮다. 두 번 연달아 빠지지 않는다.',
                '두 번 연달아 빠졌다면 의지를 탓하지 않고 목표를 줄인다.',
                '힘든 날에는 최소 행동만 하고 한 것으로 친다.')):
            self.text(L, y2 - 20 - i * 17, '·  ' + t, RG, 10)
        c.showPage()

    # ---------- 연간 달력 ----------
    def year(self):
        c = self.c
        self.start('year')
        self.header(f'{YEAR}', '날짜를 누르면 그날 일기 쪽으로', (('목표', 'goals'),))
        cw, ch = CW / 3, 172
        dx, dy = 21.5, 19
        for m in range(1, 13):
            x0 = L + ((m - 1) % 3) * cw
            y0 = TOP - 56 - ((m - 1) // 3) * ch
            self.text(x0 + 4, y0, f'{m}월', XB, 13)
            self.link(f'm{m}', x0, y0 - 6, x0 + 60, y0 + 16)
            for i, d in enumerate(DOW):
                self.text(x0 + 4 + i * dx + 7, y0 - 20, d, RG, 7, SUB, 'c')
            for r, week in enumerate(calendar.Calendar(0).monthdayscalendar(YEAR, m)):
                for i, d in enumerate(week):
                    if not d:
                        continue
                    cx, cy = x0 + 4 + i * dx + 7, y0 - 38 - r * dy
                    self.text(cx, cy, str(d), RG, 9, SUB if i >= 5 else INK, 'c')
                    self.link(f'd{m:02d}{d:02d}', cx - dx / 2, cy - 6, cx + dx / 2, cy + 13)
        c.showPage()

    # ---------- 월간 ----------
    def month(self, m):
        c = self.c
        self.start(f'm{m}', month=m)
        chips = [('연간', 'year')]
        chips.append(('‹', f'm{m - 1}' if m > 1 else None))
        chips.append(('›', f'm{m + 1}' if m < 12 else None))
        self.header(f'{m}월', str(YEAR), chips)
        y = TOP - 52
        self.text(L, y, '이 달에 집중할 것 하나', BD, 9)
        self.hline(L + 112, R, y - 3)
        weeks = calendar.Calendar(0).monthdatescalendar(YEAR, m)
        gx, gtop = L + 26, y - 22
        colw = (R - gx) / 7
        rowh = min(96, 520 / len(weeks))
        for i, d in enumerate(DOW):
            self.text(gx + i * colw + 6, gtop - 12, d, BD, 8.5, SUB if i >= 5 else INK)
        top = gtop - 18
        for r, week in enumerate(weeks):
            y2 = top - r * rowh
            wn = self.week_of(week[0])
            self.text(L + 11, y2 - 14, f'{wn}주', BD, 7.5, ACC, 'c')
            self.link(f'w{wn}', L, y2 - rowh, gx, y2)
            for i, d in enumerate(week):
                x = gx + i * colw
                inm = d.month == m
                self.box(x, y2 - rowh, colw, rowh, LINE, 0.6, WHITE if inm else None)
                col = INK if inm and i < 5 else (SUB if inm else LINE)
                self.text(x + 6, y2 - 15, str(d.day), BD if inm else RG, 10.5, col)
                if d.year == YEAR:
                    self.link(f'd{d.month:02d}{d.day:02d}', x, y2 - 24, x + colw, y2)
        bottom = top - len(weeks) * rowh
        self.text(L, bottom - 22, '메모', BD, 9)
        yy = bottom - 46
        while yy > BOT:
            self.hline(L, R, yy)
            yy -= 24
        c.showPage()

    # ---------- 주간 ----------
    def mark(self, x, y, kind, r=5.5):
        c = self.c
        c.setStrokeColor(INK)
        c.setLineWidth(0.8)
        c.setFillColor(INK)
        if kind == 'full':
            c.circle(x, y, r, stroke=1, fill=1)
        else:
            c.circle(x, y, r, stroke=1, fill=0)
            if kind == 'half':
                c.wedge(x - r, y - r, x + r, y + r, 90, 180, stroke=0, fill=1)

    def week(self, n):
        c = self.c
        mon = self.w0 + dt.timedelta(days=7 * (n - 1))
        days = [mon + dt.timedelta(days=i) for i in range(7)]
        inyear = [d for d in days if d.year == YEAR]
        months = sorted({d.month for d in inyear})
        self.start(f'w{n}', month=inyear[len(inyear) // 2].month)
        chips = [(f'{m}월', f'm{m}') for m in months]
        chips.append(('‹ 지난주', f'w{n - 1}' if n > 1 else None))
        chips.append(('다음주 ›', f'w{n + 1}' if n < self.nweeks else None))
        self.header(f'{n}주', f'{mon.month}월 {mon.day}일 – {days[6].month}월 {days[6].day}일', chips)

        top = TOP - 48
        dw, gw = 76, 84
        hh, rh, sh = 46, 44, 26
        xs = [L, L + dw, L + dw + gw, L + dw + 2 * gw, L + dw + 3 * gw, R]
        # 머리줄
        self.box(L, top - hh, CW, hh, LINE, 0.6, SOFT)
        for i in range(3):
            self.text(xs[i + 1] + 6, top - 12, f'목표 {i + 1}', RG, 7, SUB)
        self.text(xs[4] + 6, top - 12, '한 줄 메모', RG, 7, SUB)
        # 요일 줄
        for i, d in enumerate(days):
            y2 = top - hh - i * rh
            live = d.year == YEAR
            self.box(L, y2 - rh, CW, rh, LINE, 0.6, WHITE if live else None)
            col = LINE if not live else (SUB if i >= 5 else INK)
            self.text(L + 10, y2 - 27, f'{d.month}.{d.day}', XB, 12, col)
            self.text(L + dw - 10, y2 - 26, DOW[i], RG, 9, col if not live else SUB, 'r')
            if live:
                self.link(f'd{d.month:02d}{d.day:02d}', L, y2 - rh, L + dw, y2)
                for g in range(3):
                    c.setStrokeColor(LINE)
                    c.setLineWidth(0.8)
                    c.circle(xs[g + 1] + gw / 2, y2 - rh / 2, 9, stroke=1, fill=0)
        # 합계 줄
        yb = top - hh - 7 * rh
        self.box(L, yb - sh, CW, sh, LINE, 0.6, SOFT)
        self.text(L + 10, yb - 17, '한 날 / 할 날', RG, 8, SUB)
        for g in range(3):
            self.text(xs[g + 1] + gw / 2, yb - 17, '/', RG, 10, SUB, 'c')
        c.setStrokeColor(LINE)
        c.setLineWidth(0.6)
        for x in xs[1:5]:
            c.line(x, top, x, yb - sh)
        # 표시법
        ly = yb - sh - 18
        x = L
        for kind, label in (('full', '했다'), ('half', '최소만 했다'), ('none', '못 했다')):
            self.mark(x + 6, ly + 3, kind)
            self.text(x + 17, ly, label, RG, 8.5, SUB)
            x += 30 + sw(label, RG, 8.5)
        self.text(R, ly, '두 번 연달아 비면 목표를 줄입니다.', RG, 8.5, SUB, 'r')
        # 돌아보기
        ry = ly - 34
        self.text(L, ry, '돌아보기', XB, 13)
        self.text(L + 62, ry, '일요일에 5분', RG, 9, SUB)
        qs = (('잘 된 것 하나', ''),
              ('막힌 것과 그 까닭', '의지 말고 시간 · 장소 · 상황으로'),
              ('다음 주에 바꿀 것 하나', ''))
        bh = (ry - 14 - BOT - 16) / 3
        for i, (q, hint) in enumerate(qs):
            y2 = ry - 14 - i * (bh + 8)
            self.box(L, y2 - bh, CW, bh, LINE, 0.6, WHITE, 6)
            self.text(L + 10, y2 - 16, q, BD, 9)
            if hint:
                self.text(L + 16 + sw(q, BD, 9), y2 - 16, hint, RG, 8, SUB)
        c.showPage()

    # ---------- 일기 ----------
    def day(self, d):
        c = self.c
        self.start(f'd{d.month:02d}{d.day:02d}', month=d.month)
        wn = self.week_of(d)
        prev, nxt = d - dt.timedelta(days=1), d + dt.timedelta(days=1)
        chips = [(f'{d.month}월', f'm{d.month}'), (f'{wn}주', f'w{wn}'),
                 ('‹', f'd{prev.month:02d}{prev.day:02d}' if prev.year == YEAR else None),
                 ('›', f'd{nxt.month:02d}{nxt.day:02d}' if nxt.year == YEAR else None)]
        self.header(f'{d.month}월 {d.day}일', DOW[d.weekday()] + '요일', chips)
        y = TOP - 62
        while y > BOT:
            self.hline(L, R, y)
            y -= 26
        c.showPage()

    # ---------- 전체 ----------
    def build(self):
        c = self.c
        self.cover()
        self.goals()
        self.year()
        c.addOutlineEntry('목표', 'goals', 0)
        c.addOutlineEntry('연간 달력', 'year', 0)
        c.addOutlineEntry('월간', 'm1', 0, closed=1)
        for m in range(1, 13):
            self.month(m)
            c.addOutlineEntry(f'{m}월', f'm{m}', 1)
        c.addOutlineEntry('주간', 'w1', 0, closed=1)
        for n in range(1, self.nweeks + 1):
            self.week(n)
            c.addOutlineEntry(f'{n}주', f'w{n}', 1)
        c.addOutlineEntry('일기', 'd0101', 0, closed=1)
        d = dt.date(YEAR, 1, 1)
        while d.year == YEAR:
            if d.day == 1:
                c.addOutlineEntry(f'{d.month}월', f'd{d.month:02d}01', 1)
            self.day(d)
            d += dt.timedelta(days=1)
        c.showOutline()
        c.save()


if __name__ == '__main__':
    Planner(sys.argv[1], sys.argv[2]).build()
