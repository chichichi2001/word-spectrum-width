# 新約聖書 39 言語とランダムテキストの頻度スペクトル

言語処理学会第 33 回年次大会（NLP2027）に投稿した同じ題の論文（本田千紗）のコードとデータです。論文の日本語版と英語版は[プレプリント](https://doi.org/10.5281/zenodo.25673679)で読めます。予稿集へのリンクは公開されたら足します。

文章の中には 1 回しか出てこない語もあれば、何百回も出てくる語もあります。「1 回だけ出た語が何種類、2 回出た語が何種類」と並べた表を頻度スペクトルと呼びます。この論文では 39 言語の新約聖書の頻度スペクトルを、それぞれの文字の並びだけをまねて作ったランダムテキストの頻度スペクトルと比べました。

比べるのに使ったのは δ という 1 つの数です。Frahm と Shepelyansky の統計力学の模型（[arXiv:2611.14039](https://arxiv.org/abs/2611.14039)）を頻度スペクトルに当てはめて求めます。δ は、語の種類が回数の桁ごとに均等に並ぶ範囲が何桁続くかを表します。「10〜100 回出た語と 100〜1,000 回出た語が同じ種類数ずつある」というような並び方が、何桁ぶん続くかということです。

39 言語の新約聖書の δ は 1.9〜5.1 に収まり、サンスクリットを除くと 1.9〜3.5 でした。ランダムテキストの多くはこの範囲の外に出ました。

![図 1：39 言語の原文と生成文の δ](figures/fig1.png)

青い丸が実際の新約聖書の文章（以下、原文）、ほかの記号がランダムテキスト（文字 n-gram の生成文）です。灰色の帯は原文 39 言語の δ の範囲（1.9〜5.1）です。

*Code and data for a Japanese conference paper on the word-frequency spectra of the New Testament in 39 languages and of random texts generated from them. The data are counts only; no words are included. Comments in the code are in English. The paper is available in English and Japanese as a [preprint](https://doi.org/10.5281/zenodo.25673679).*

## 自分の文章で δ を測る

Python 3.13 で動作を確認しています。`pip install -r requirements.txt` のあと、測りたい文章を `text.txt` という名前でこのフォルダに置き、このフォルダで Python を起動して次を実行します。

```python
from collections import Counter
from spectrum_width.fit import measure
from spectrum_width.texts import words_common
text = open("text.txt", encoding="utf-8").read()
words = words_common(text)[:30_000]
print(measure(Counter(words).values())["delta"])
```

当てはめの答えが決まらなかったときは `None` と表示されます。

δ は文章の長さと語の区切り方によって変わります。論文で原文が収まった範囲（1.9〜5.1）と比べるときは、先頭の 3 万語を使い、論文と同じ方法で語を区切ってください。

### 語の区切り方

論文では言語ごとに次の方法で語を区切りました。どの関数も `spectrum_width/texts.py` にあります。

| 言語 | 区切り方 | 関数 |
|---|---|---|
| 日本語 | fugashi と unidic-lite で形態素解析をする | `words_japanese(text)` |
| 中国語 | jieba で単語分割をする | `words_chinese(text, dictionary)`（`dictionary` は [`dict.txt.big`](https://github.com/fxsjy/jieba/blob/master/extra_dict/dict.txt.big) を保存した場所） |
| トルコ語 | 空白と記号で区切る（小文字にそろえるとき i と ı を区別する） | `words_common(text, turkish=True)` |
| ほかの 36 言語 | 空白と記号で区切る | `words_common(text)` |

空白と記号で区切る言語では、大文字を小文字にそろえ、間に空白も記号もはさまずに書かれた部分を 1 語と数えます。目に見えない結合用の文字（U+200C と U+200D）では区切りません。たとえばアラビア語の接続詞や前置詞には次の語につなげて書くものがあり、サンスクリットには連声（サンディ）で語どうしがつながる所があります。どちらも分けていません。逆にベトナム語は空白が音節ごとに入るので、音節を 1 語と数えています。

空白で語を区切らない言語のうち、この論文で扱ったのは日本語と中国語だけです。タイ語などを測るときは、その言語用の単語分割の道具で先に語に分けてください。

## フォルダの中身

| 場所 | 内容 |
|---|---|
| `spectrum_width/` | 模型、当てはめ、ランダムテキストの生成などのコード |
| `scripts/` | 論文の数値や図を再現するスクリプト |
| `data/` | 頻度スペクトルと当てはめの結果（[説明](data/README.md)） |
| `figures/` | 論文の図 1〜3 |
| `prereg/` | 計算の前に決めておいた問い・判定基準・予想とその結果（事前登録。[説明](prereg/README.md)） |
| `recompute/` | 別に書いたコードで計算を検証した記録（[説明](recompute/README.md)） |

`spectrum_width/` の中は次のとおりです。

| ファイル | 内容 | 論文 |
|---|---|---|
| `model.py` | 模型 | 2.1、付録 A.1 |
| `fit.py` | 当てはめと δ の計算 | 2.1、2.3、付録 A.2 |
| `generate.py` | 文字 n-gram による生成、文字の置き換え、Zipf の法則の形をした表 | 3.1、4.4、付録 A.3 |
| `texts.py` | 文章の取得と語への分割 | 3.1、3.2 |
| `tables.py` | データの読み込みと、2・3・4 回出た語から δ を近似する式 | 4.3 |

## 論文の結果を再現する

| コマンド | 内容 | 時間の目安（2 コア） |
|---|---|---|
| `python3 scripts/paper_numbers.py` | 論文の数値を `data/` から計算し、論文に書いた値と 1 つずつ照合する | 約 30 秒 |
| `python3 scripts/figures.py` | 図 1〜3 を描く（フォント Noto Sans CJK JP が必要） | 数秒 |
| `python3 scripts/refit.py quick` | 原文 39 言語と Zipf の法則の形をした表について当てはめをやり直し、保存した δ と比べる | 1〜2 分 |
| `python3 scripts/refit.py` | 頻度スペクトルをすべて保存している 527 個の表について当てはめをやり直し、保存した δ と比べる | 約 35 分 |
| `python3 recompute/run.py original` | 別に書いたコードで原文 39 言語の当てはめをやり直す | 3〜4 分 |
| `python3 scripts/from_source.py new_testament voynich` | 文章を配布元から取得し、頻度スペクトルを作り直して `data/` と照合する | 数分（ネットワークが必要） |
| `python3 scripts/from_source.py works` | 40 作品の原文について同じことをする | 数分（ネットワークが必要） |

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
| 付録 A.5（法律、4.4 の量 A との比較） | `new_testament.json`、`books_and_laws.json` | |
| 付録 A.5（ヴォイニッチ手稿の 7 種類の書き起こし） | `voynich_transliterations.json` | なし（記録は `prereg/2` の最後） |
| 付録 A.5（文字の数え方の影響） | `letter_forms.json` | `prereg/6` |
| 付録 A.5（コデックス・セラフィニアヌス） | `codex_seraphinianus.json` | `prereg/7` |
| 付録 A.4（語の区切りの誤りを直す前の値） | `before_correction.json` | |

## 元の文章の扱い

元の文章とそこに出てくる語は、このリポジトリには入っていません。公開しているのは、語そのものを含まない回数の集計と当てはめの結果、文章の配布元の URL、ファイルのハッシュ値です。元の文章の権利はそれぞれの権利者にあります。出典は [data/README.md](data/README.md) にまとめました。

## 生成 AI の利用

コードの作成、計算の実行、設計の見直し、計算の検証に生成 AI の Claude（Anthropic）を使いました。内容の責任は著者が負います。

## ライセンス

コードと、このリポジトリのために作成した表・図・文書は MIT ライセンスで公開します。
