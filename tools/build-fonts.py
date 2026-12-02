#!/usr/bin/env python3
"""把網站用到的字型縮成「只含網站上出現的字」的 woff2，放在 fonts/，並產生 fonts/fonts.css。

為什麼：不從 Google Fonts 載入（歐盟 GDPR：載入第三方字型會把訪客 IP 傳給 Google），改成自己託管。
網站文字是固定的，只留用到的字，檔案很小。**改了網站文字之後要重跑一次**，不然新字會用備用字型顯示。

用法（需要 fonttools 與 brotli：pip install fonttools brotli）：
  python3 tools/build-fonts.py <放 TTF 的資料夾>
資料夾裡要有 Huninn-400.ttf、NotoSansTC-400.ttf、NotoSansTC-500.ttf、NotoSansTC-700.ttf
（從 Google Fonts 下載的原始字型，兩者都是 SIL Open Font License 1.1）。
"""
import html, pathlib, re, sys
from fontTools import subset

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = [('Huninn', 400), ('NotoSansTC', 400), ('NotoSansTC', 500), ('NotoSansTC', 700)]
FAMILY = {'Huninn': 'Huninn', 'NotoSansTC': 'Noto Sans TC'}

def site_text():
    chars = set(chr(c) for c in range(0x20, 0x7f))  # 英數與標點全部留著
    chars |= set('，。、；：？！「」『』（）《》〈〉…—–～・·‧→←↑↓×÷％＋－／｜　“”‘’©®™•★☆♪')
    for f in sorted(ROOT.rglob('*.html')):
        s = f.read_text(encoding='utf-8')
        s = re.sub(r'<style.*?</style>', '', s, flags=re.S)
        chars |= set(html.unescape(s))
    return ''.join(sorted(c for c in chars if ord(c) >= 0x20))

def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = pathlib.Path(sys.argv[1])
    text = site_text()
    out = ROOT / 'fonts'
    out.mkdir(exist_ok=True)
    css = ['/* 由 tools/build-fonts.py 產生，不要手改。字型授權：SIL Open Font License 1.1（Huninn：justfont；Noto Sans TC：Google／Adobe） */']
    for name, w in FONTS:
        dst = out / f'{name}-{w}.woff2'
        opts = subset.Options()
        opts.flavor = 'woff2'
        opts.layout_features = ['*']
        opts.name_IDs = ['*']  # 保留授權與著作權資訊
        opts.name_languages = ['*']
        font = subset.load_font(str(src / f'{name}-{w}.ttf'), opts)
        sub = subset.Subsetter(opts)
        sub.populate(text=text)
        sub.subset(font)
        subset.save_font(font, str(dst), opts)
        css.append(f"@font-face {{ font-family: '{FAMILY[name]}'; font-style: normal; font-weight: {w}; font-display: swap; src: url('{dst.name}') format('woff2'); }}")
        print(f'{dst.name}: {dst.stat().st_size // 1024} KB')
    (out / 'fonts.css').write_text('\n'.join(css) + '\n', encoding='utf-8')
    print(f'{len(text)} 個字')

if __name__ == '__main__':
    main()
