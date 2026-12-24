# データ

どのファイルも JSON。表 1 つは次の形をしている。

| 名前 | 意味 |
|---|---|
| `N`、`V` | 語の総数、語の種類の数 |
| `spectrum` | 頻度のスペクトル。`{"1": 2676, "2": 1103, …}` は、1 回出た語が 2,676 種類、2 回出た語が 1,103 種類という意味 |
| `a`、`eps`、`mu` | 当てはめた模型のパラメータ（論文 2.1） |
| `delta` | δ（論文 2.3） |
| `decided` | 当てはめが決まったか（付録 A.2） |
| `seed_label` | 生成文の乱数の種のもとになる文字列（`spectrum_width.generate.seed_of`） |

語は入っていない。`spectrum` がない表は、当てはめの値だけを保存したもの。

| ファイル | 中身 |
|---|---|
| `new_testament.json` | 新約聖書 39 言語の原文と、文字 1・2・3-gram の生成文（各 3 万語）。取得元の URL と SHA-256、道具の版も入っている |
| `new_testament_other_seeds.json` | 生成文を別の種 3 つで作り直した δ |
| `new_testament_text_length.json` | 原文の 3 千・1 万・3 万・10 万語の δ |
| `near_best_fits.json` | 距離が最小の 1.05 倍以内の点の間で δ が動く範囲と、データにある富の幅（桁） |
| `letter_forms.json` | 文字を語の中の位置で分けて数えたときの、3-gram の生成文の δ |
| `misread_letters.json` | 文字を 5%・18% の割合で別の文字に置き換えた原文の δ（`voynich` の行はヴォイニッチ手稿） |
| `forty_works.json` | 4.3 の式を見つけるのに使った、英語の 20 作品と日本語の 20 作品（3 万語と 10 万語）。英語の生成文の文字は a〜z だけ |
| `books_and_laws.json` | 4.3 の式を確かめるのに使った、本 20 冊と法律 5 本。スペクトルは 1〜10 回だけを保存した |
| `zipf_tables.json` | Zipf の形の表（4.4） |
| `voynich.json` | ヴォイニッチ手稿（書き起こし RF1b-er）の原文と生成文。`merged glyphs` は ch・sh などを 1 文字にまとめた書き方 |
| `voynich_transliterations.json` | 8 つの書き起こしのファイルでの δ（3 万語と 1 万語） |
| `codex_seraphinianus.json` | コデックス・セラフィニアヌスの書き起こしの原文と生成文 |

## 本文の出どころ

- **新約聖書**：[BibleNLP の eBible コーパス](https://github.com/BibleNLP/ebible)（もとは [eBible.org](https://ebible.org)）と、[100 言語の聖書コーパス](https://github.com/christos-c/bible-corpus)。`license_listed` は、eBible.org などで確かめたライセンスの表示（`null` は確かめた記録がないもの）。`nhe-nheNT`、`qub-qub`、`quc-qucNNT` の著作権は Wycliffe Bible Translators, Inc. にある。
- **英語の 20 作品**：[Standard Ebooks](https://standardebooks.org)。
- **日本語の 20 作品**：[青空文庫](https://www.aozora.gr.jp)。
- **本 20 冊**：[Project Gutenberg](https://www.gutenberg.org)。
- **法律**：[e-Gov 法令検索](https://laws.e-gov.go.jp)（デジタル庁）。
- **ヴォイニッチ手稿**：R. Zandbergen のサイト [voynich.nu](https://voynich.nu) の書き起こし。
- **コデックス・セラフィニアヌス**：M. Ponzi の書き起こし（codex_seraphinianus_ocr、コミット 6bc7c93）。作者の許可を得て使った。
