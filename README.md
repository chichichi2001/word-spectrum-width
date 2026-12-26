# 新約聖書 39 言語とランダムテキストの頻度スペクトル：コードとデータ

本田千紗「新約聖書 39 言語とランダムテキストの頻度スペクトル」（言語処理学会第 33 回年次大会へ投稿する予稿）で使ったコード、語の回数の表、当てはめの値、計算の前に固定した計画の公開用リポジトリ。

語が何回ずつ出てくるかの表に、Frahm と Shepelyansky の統計力学の模型（[arXiv:2611.14039](https://arxiv.org/abs/2611.14039)）を当てはめ、語の種類が回数の桁ごとに均等に並ぶ範囲の桁数 δ を求める。

*Code, word-count tables (numbers only, no words), fitted values and pre-registered plans for a Japanese conference paper on the frequency spectra of the New Testament in 39 languages. Comments in the code are in English.*

## 中身

| 場所 | 中身 |
|---|---|
| `spectrum_width/model.py` | 模型（論文 2.1、付録 A.1） |
| `spectrum_width/fit.py` | 当てはめと δ（2.1・2.3、付録 A.2） |
| `spectrum_width/generate.py` | 文字 n-gram の生成文（3.1、付録 A.3）、文字の形の書き換え、文字の読み違い、Zipf の形の表 |
| `spectrum_width/texts.py` | 本文の取り方と語の切り方（3.1・3.2） |
| `spectrum_width/tables.py` | データの読み込みと、4.3 の式 |
| `scripts/` | 数・図・当てはめを作り直すスクリプト（下） |
| `data/` | 語の回数の表と当てはめの値（[data/README.md](data/README.md)） |
| `figures/` | 論文の図 1〜3 |
| `prereg/` | 計算の前に固定した問い・判定の決まり・予想と、その結果（[prereg/README.md](prereg/README.md)） |
| `recompute/` | 計算のやり直しの記録と、そのとき書かれた独立なコード（[recompute/README.md](recompute/README.md)） |

## 作り直し方

Python 3.13 で確かめた。`pip install -r requirements.txt` のあと、このフォルダで：

| コマンド | すること | 時間のめやす（2 コア） |
|---|---|---|
| `python3 scripts/paper_numbers.py` | 論文の数を data/ から計算し、論文に書いた値と 1 つずつ比べる | 数秒 |
| `python3 scripts/figures.py` | 図 1〜3 を作る（フォント Noto Sans CJK JP が要る） | 数秒 |
| `python3 scripts/refit.py quick` | 原文 39 言語と Zipf の形の表を当てはめ直す | 1〜2 分 |
| `python3 scripts/refit.py` | スペクトルのある表をすべて当てはめ直す | 35 分くらい |
| `python3 recompute/run.py original` | 独立に書かれたコードで原文 39 言語を当てはめ直す | 3〜4 分 |
| `python3 scripts/from_source.py new_testament voynich` | 本文を取り直し、語に切り、生成文を作り直して、表が同じになるかを確かめる | 数分（ネットワークが要る） |

自分の文章の δ を測るとき：

```python
from collections import Counter
from spectrum_width.fit import measure
words = open("text.txt", encoding="utf-8").read().split()[:30_000]
print(measure(Counter(words).values())["delta"])
```

δ は語数で変わるので、論文の範囲（1.9〜4.4）と比べるときは 3 万語にそろえる。

## どの数がどのファイルから来たか

| 論文 | データ | 計画・記録 |
|---|---|---|
| 図 1、4.1、4.2 | `new_testament.json` | `prereg/1` |
| 図 2、4.3、A.4 | `new_testament.json`、`forty_works.json`（式を見つけた側）、`books_and_laws.json`（確かめた側） | `prereg/3` |
| 4.4 | `zipf_tables.json` | `prereg/4` |
| 図 3、4.5 | `voynich.json`、`voynich_transliterations.json`、`new_testament.json` | `prereg/2` |
| 限界：近い当てはまりの間の δ の動き | `near_best_fits.json` | `prereg/5` |
| 限界：文字の読み違い | `misread_letters.json` | |
| A.5：語数 | `new_testament_text_length.json` | |
| A.5：乱数の種 | `new_testament_other_seeds.json` | |
| A.5：単純な比、法律、A との比べ | `new_testament.json`、`books_and_laws.json` | |
| A.5：書き起こし 7 種 | `voynich_transliterations.json` | `prereg/2` の最後 |
| A.5：文字の数え方 | `letter_forms.json` | `prereg/6` |
| A.5：コデックス・セラフィニアヌス | `codex_seraphinianus.json` | `prereg/7` |

## 本文について

本文と語は入れていない。公開するのは、語を伏せた回数の表、まとめの値、取得元の URL とハッシュだけである。本文の権利はそれぞれの権利者にある。出どころは [data/README.md](data/README.md) に書いた。

## 生成 AI の使用

コードの作成、計算の実行、設計の見直しと計算のやり直しに、生成 AI の Claude（Anthropic）を使った。内容の責任は著者が負う。

## ライセンス

コードと、このリポジトリで作った表・図・文書は MIT ライセンス。
