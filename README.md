# 新約聖書 39 言語とランダムテキストの頻度スペクトル

言語処理学会第 33 回年次大会（NLP2027）に投稿した同じ題の論文（本田千紗）の、コードとデータです。

文章の中には、1 回しか出てこない語もあれば、何千回も出てくる語もあります。「n 回出た語が何種類あるか」を並べた表を、頻度スペクトルと呼びます。この論文では、39 言語の新約聖書と、文字の並びだけをまねて作ったランダムテキストについて、頻度スペクトルを比べました。

比べるのに使ったのは δ という 1 つの数です。Frahm と Shepelyansky の統計力学の模型（[arXiv:2611.14039](https://arxiv.org/abs/2611.14039)）を頻度スペクトルに当てはめて求めます。δ は、語の種類が回数の桁ごとに均等に並ぶ範囲が、何桁続くかを表します。

![図 1：39 言語の原文と生成文の δ](figures/fig1.png)

青い丸が原文、ほかの記号がランダムテキスト（文字 n-gram の生成文）です。灰色の帯は、原文 39 言語の δ の範囲（1.9〜4.4）です。

*Code and data for a Japanese conference paper on the word-frequency spectra of the New Testament in 39 languages and of random texts generated from them. The data are counts only; no words are included. Comments in the code are in English.*

## 自分の文章で δ を測る

Python 3.13 で動作を確認しています。`pip install -r requirements.txt` のあと、このフォルダで次を実行します。

```python
from collections import Counter
from spectrum_width.fit import measure
words = open("text.txt", encoding="utf-8").read().split()[:30_000]
print(measure(Counter(words).values())["delta"])
```

δ は文章の長さによって変わります。論文の範囲（1.9〜4.4）と比べるときは、3 万語にそろえてください。この例は空白で語を区切るので、日本語や中国語の文章は、先に語に分けておく必要があります。

## フォルダの中身

| 場所 | 内容 |
|---|---|
| `spectrum_width/` | 模型、当てはめ、ランダムテキストの生成などのコード |
| `scripts/` | 論文の数値や図を再現するスクリプト |
| `data/` | 頻度スペクトルと、当てはめの結果（[説明](data/README.md)） |
| `figures/` | 論文の図 1〜3 |
| `prereg/` | 計算の前に決めておいた問い・判定基準・予想と、その結果（[説明](prereg/README.md)） |
| `recompute/` | 別に書いたコードで計算を検証した記録（[説明](recompute/README.md)） |

`spectrum_width/` の中は次のとおりです。

| ファイル | 内容 | 論文 |
|---|---|---|
| `model.py` | 模型 | 2.1、付録 A.1 |
| `fit.py` | 当てはめと δ の計算 | 2.1、2.3、付録 A.2 |
| `generate.py` | 文字 n-gram による生成、文字の置き換え、Zipf の法則の形をした表 | 3.1、4.4、付録 A.3 |
| `texts.py` | 文章の取得と、語への分割 | 3.1、3.2 |
| `tables.py` | データの読み込みと、2・3・4 回出た語から δ を近似する式 | 4.3 |

## 論文の結果を再現する

| コマンド | 内容 | 時間の目安（2 コア） |
|---|---|---|
| `python3 scripts/paper_numbers.py` | 論文の数値を `data/` から計算し、論文に書いた値と 1 つずつ照合する | 数秒 |
| `python3 scripts/figures.py` | 図 1〜3 を描く（フォント Noto Sans CJK JP が必要） | 数秒 |
| `python3 scripts/refit.py quick` | 原文 39 言語と、Zipf の法則の形をした表について、当てはめをやり直す | 1〜2 分 |
| `python3 scripts/refit.py` | 頻度スペクトルのあるすべての表について、当てはめをやり直す | 約 35 分 |
| `python3 recompute/run.py original` | 別に書いたコードで、原文 39 言語の当てはめをやり直す | 3〜4 分 |
| `python3 scripts/from_source.py new_testament voynich` | 文章を配布元から取得し、頻度スペクトルを作り直して `data/` と照合する | 数分（ネットワークが必要） |

## 論文とデータの対応

| 論文 | データ | 事前の計画 |
|---|---|---|
| 図 1、4.1、4.2 | `new_testament.json` | `prereg/1` |
| 図 2、4.3、付録 A.4 | `new_testament.json`、`forty_works.json`（式を見つけたデータ）、`books_and_laws.json`（式を検証したデータ） | `prereg/3` |
| 4.4 | `zipf_tables.json` | `prereg/4` |
| 図 3、4.5 | `voynich.json`、`voynich_transliterations.json`、`new_testament.json` | `prereg/2` |
| 限界（ほぼ同じ良さで当てはまる範囲での δ の動き） | `near_best_fits.json` | `prereg/5` |
| 限界（文字の読み違いの影響） | `misread_letters.json` | |
| 付録 A.5（文章の長さの影響） | `new_testament_text_length.json` | |
| 付録 A.5（乱数の種の影響） | `new_testament_other_seeds.json` | |
| 付録 A.5（単純な比との比較、法律、A との比較） | `new_testament.json`、`books_and_laws.json` | |
| 付録 A.5（ヴォイニッチ手稿の 7 種類の書き起こし） | `voynich_transliterations.json` | `prereg/2` の最後 |
| 付録 A.5（文字の数え方の影響） | `letter_forms.json` | `prereg/6` |
| 付録 A.5（コデックス・セラフィニアヌス） | `codex_seraphinianus.json` | `prereg/7` |

## 元の文章の扱い

元の文章と、そこに出てくる語は、このリポジトリには入っていません。公開しているのは、語を取り除いた回数の集計と当てはめの結果、文章の配布元の URL、ファイルのハッシュ値です。元の文章の権利は、それぞれの権利者にあります。出典は [data/README.md](data/README.md) にまとめました。

## 生成 AI の利用

コードの作成、計算の実行、設計の見直し、計算の検証に、生成 AI の Claude（Anthropic）を使いました。内容の責任は著者が負います。

## ライセンス

コードと、このリポジトリのために作成した表・図・文書は、MIT ライセンスで公開します。
