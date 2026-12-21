"""事典の「関連項目」（rel）を、項目どうしの名前と本文からつなぐ。
  python3 tools/relate.py        3科目すべてをつなぎ直す（手でつけた関連項目は先頭に残す）
つなぐ順（1項目あたり MAX 件まで）：
  1. すでにある関連項目（手でつけたもの）
  2. 名前の親子（「髄膜炎」と「細菌性髄膜炎の治療」のように、一方の名前がもう一方の名前に含まれる）
  3. 本文に名前が出てくる項目（出てくる順）
  4. その項目の名前を本文に含む項目（同じ分野を優先）
項目名は括弧の中を除いた部分（3字以上）と略称（ab）で照合する。英字の略称は単語として出てくるときだけ当てる。つながりは互いに張られるとは限らない。
"""
import re
from datalib import SUBJECTS, read, write

MAX = 10
MIN_CORE = 3
# 一般的すぎて、本文に出ても関連とはいえない語
SKIP = {'ショック', '発熱', '脱水', '貧血', '浮腫', '低血糖', '頭痛', '腹痛', '嘔吐', '意識障害', 'けいれん', '黄疸'}


def core(n):
    c = n
    while True:
        d = re.sub(r'[（(][^（）()]*[）)]', '', c)
        if d == c:
            break
        c = d
    return c.strip()


def plain(b):
    return re.sub(r'\{\{|\}\}', '', b)


def relate(encyc):
    names = [e['n'] for e in encyc]
    cores = {e['n']: core(e['n']) for e in encyc}
    usable = [n for n in names if len(cores[n]) >= MIN_CORE and cores[n] not in SKIP]
    body = {e['n']: plain(e['b']) for e in encyc}
    cat = {e['n']: e.get('c') for e in encyc}
    # 照合に使う語：括弧を除いた名前と略称
    terms = {n: [cores[n]] for n in usable}
    for e in encyc:
        for t in re.split(r'[、,/／]', e.get('ab') or ''):
            t = t.strip()
            if len(t) >= MIN_CORE and t not in SKIP and t != cores[e['n']]:
                terms.setdefault(e['n'], []).append(t)
    pat = {}
    for n, ts in terms.items():
        ps = []
        for t in ts:
            if re.fullmatch(r'[A-Za-z0-9\-. ]+', t):
                ps.append(re.compile(r'(?<![A-Za-z0-9])' + re.escape(t) + r'(?![A-Za-z0-9])'))
            else:
                ps.append(re.compile(re.escape(t)))
        pat[n] = ps
    # 本文に出てくる項目（出現位置の順）
    ment = {}
    for e in encyc:
        hits = []
        for n, ps in pat.items():
            if n == e['n']:
                continue
            pos = [m.start() for p in ps for m in [p.search(body[e['n']])] if m]
            if pos:
                hits.append((min(pos), n))
        ment[e['n']] = [n for _, n in sorted(hits)]
    back = {n: [] for n in names}
    for a, lst in ment.items():
        for b in lst:
            back[b].append(a)
    out = {}
    for e in encyc:
        n = e['n']
        fam = [m for m in usable if m != n and cores[m] != cores[n]
               and (cores[m] in n or (len(cores[n]) >= MIN_CORE and cores[n] in m))]
        bk = sorted(back[n], key=lambda m: (cat[m] != cat[n], len(m)))
        rel = []
        for m in list(e.get('rel') or []) + fam + ment[n] + bk:
            if m != n and m in cores and m not in rel:
                rel.append(m)
            if len(rel) >= MAX:
                break
        out[n] = rel
    return out


def main():
    for s in SUBJECTS:
        pre, d, tail = read(s)
        en = d['raw']['encyc']
        rel = relate(en)
        for e in en:
            if rel[e['n']]:
                e['rel'] = rel[e['n']]
            else:
                e.pop('rel', None)
        write(s, pre, d, tail)
        n0 = sum(1 for e in en if not e.get('rel'))
        avg = sum(len(e.get('rel') or []) for e in en) / len(en)
        print('%s: 事典 %d項目、関連項目なし %d項目、平均 %.1f件' % (s, len(en), n0, avg))


if __name__ == '__main__':
    main()
