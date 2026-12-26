# データの説明

ファイルはすべて JSON 形式です。1 つの文章についての結果は、次の項目でできています。

| 項目 | 意味 |
|---|---|
| `N`、`V` | 語の総数と、語の種類の数 |
| `spectrum` | 頻度スペクトル。たとえば `{"1": 2676, "2": 1103, …}` は、1 回だけ出た語が 2,676 種類、2 回出た語が 1,103 種類あることを表す |
| `a`、`eps`、`mu` | 当てはめで得た模型のパラメータ（論文 2.1） |
| `delta` | δ（論文 2.3） |
| `decided` | 当てはめの答えが 1 つに決まったかどうか（付録 A.2） |
| `seed_label` | ランダムテキストを作るときの、乱数の種の元になる文字列（`spectrum_width.generate.seed_of` で使う） |

語そのものは入っていません。`spectrum` の項目がないものは、当てはめの結果だけを保存しています。

## ファイルの一覧

| ファイル | 内容 |
|---|---|
| `new_testament.json` | 新約聖書 39 言語の原文と、文字 1・2・3-gram の生成文（各 3 万語）。配布元の URL、SHA-256、使った道具のバージョンも含む |
| `new_testament_other_seeds.json` | 別の乱数の種 3 つで生成した文章の δ |
| `new_testament_text_length.json` | 原文の長さを 3 千・1 万・3 万・10 万語に変えたときの δ |
| `near_best_fits.json` | 当てはめの距離が最小値の 1.05 倍以内に収まる範囲で、δ がどれだけ動くか。データにある富の幅（桁）も含む |
| `letter_forms.json` | 語の中の位置によって文字を区別したときの、3-gram の生成文の δ |
| `misread_letters.json` | 原文の文字の 5% または 18% を別の文字に置き換えたときの δ（`voynich` の行はヴォイニッチ手稿） |
| `forty_works.json` | 英語 20 作品と日本語 20 作品（各 3 万語と 10 万語）。4.3 の式を見つけるのに使った。英語の生成文に使った文字は a〜z だけ |
| `books_and_laws.json` | 本 20 冊と法律 5 本。4.3 の式を検証するのに使った。頻度スペクトルは 1〜10 回の部分だけを保存 |
| `zipf_tables.json` | Zipf の法則の形をした人工の表（4.4） |
| `voynich.json` | ヴォイニッチ手稿（書き起こし RF1b-er）の原文と生成文。`merged glyphs` は、ch や sh などを 1 文字と数えた場合 |
| `voynich_transliterations.json` | ヴォイニッチ手稿の書き起こし 8 ファイルの δ（3 万語と 1 万語） |
| `codex_seraphinianus.json` | コデックス・セラフィニアヌスの書き起こしの原文と生成文 |

## 元の文章の出典

- **新約聖書**：[BibleNLP の eBible コーパス](https://github.com/BibleNLP/ebible)（元は [eBible.org](https://ebible.org)）と、[100 言語の聖書コーパス](https://github.com/christos-c/bible-corpus)。`license_listed` は、eBible.org などに表示されていたライセンスです（確認した記録がないものは `null`）。`nhe-nheNT`、`qub-qub`、`quc-qucNNT` の著作権は Wycliffe Bible Translators, Inc. にあります。
- **英語 20 作品**：[Standard Ebooks](https://standardebooks.org)
- **日本語 20 作品**：[青空文庫](https://www.aozora.gr.jp)
- **本 20 冊**：[Project Gutenberg](https://www.gutenberg.org)
- **法律**：[e-Gov 法令検索](https://laws.e-gov.go.jp)（デジタル庁）
- **ヴォイニッチ手稿**：R. Zandbergen 氏のサイト [voynich.nu](https://voynich.nu) で公開されている書き起こし
- **コデックス・セラフィニアヌス**：M. Ponzi 氏の書き起こし（codex_seraphinianus_ocr、コミット 6bc7c93）。許可を得て使用しました
