# データの説明

ファイルはすべて JSON 形式です。1 つの文章（原文または生成文）の結果には次の項目があります。

| 項目 | 意味 |
|---|---|
| `N`、`V` | 語の総数と語の種類の数 |
| `spectrum` | 頻度スペクトル。たとえば `{"1": 2676, "2": 1103, …}` は、1 回だけ出た語が 2,676 種類、2 回出た語が 1,103 種類あることを表す |
| `a`、`eps`、`mu` | 当てはめで得た模型のパラメータ（論文 2.1） |
| `delta` | δ（論文 2.3） |
| `decided` | 当てはめが決まったかどうか（条件は付録 A.2）。公開しているデータではすべて `true` |
| `seed_label` | ランダムテキストを作るときの乱数の種の元になる文字列（`spectrum_width.generate.seed_of` で使う）。作業中の呼び名が入っている（`M0`・`M1`・`M2` は文字 1・2・3-gram、`W1b` は手で選んだ本、`H1b` はくじで選んだ本） |
| `tokenizer` | 語の区切り方。`common` は空白と記号で区切る方法、`ja`・`zh`・`tr` は日本語・中国語・トルコ語用の方法 |
| `chosen` | 手で選んだ本（`by hand`）か、くじで選んだ本（`by lot`）か |
| `mean_word_length` | 語の平均の長さ（符号位置の数）。論文の図 1 と図 3 の横軸 |
| `characters_in_model` | 文字 n-gram のモデルにある文字の種類の数（語の切れ目の記号を含む） |

語そのものは入っていません。`spectrum` の項目がないものは当てはめの結果だけを保存しています。

## ファイルの一覧

| ファイル | 内容 |
|---|---|
| `new_testament.json` | 新約聖書 39 言語の原文と、文字 1・2・3-gram の生成文（各 3 万語）。配布元の URL、SHA-256、使った道具のバージョンも含む。4 言語は 2026-12-27 に直した値（[説明](../prereg/README.md#計算のあとの訂正)） |
| `before_correction.json` | その 4 言語の直す前の値。論文では使っていない |
| `new_testament_other_seeds.json` | 別の乱数の種 3 つで生成した文章の δ |
| `new_testament_text_length.json` | 原文の長さを 3 千・1 万・3 万・10 万語に変えたときの δ（10 万語に届くのは 32 言語） |
| `near_best_fits.json` | 当てはめの距離が最小値の 1.05 倍以内に収まる範囲での δ の最小（`delta_min`）と最大（`delta_max`）、データにある富の幅（`observed_decades`、桁） |
| `letter_forms.json` | 語の中の位置によって文字を区別したときの 3-gram の生成文の δ。`position forms` は語頭・語中・語末・1 文字の語の 4 つの形、`position numbers` は語の中の何文字目かで区別した場合。`RF1b-er` の行はヴォイニッチ手稿 |
| `misread_letters.json` | 原文の文字の 5% または 18% を別の文字に置き換えたときの δ（`Voynich` の行はヴォイニッチ手稿） |
| `forty_works.json` | 英語 20 作品と日本語 20 作品（各 3 万語と 10 万語）。4.3 の式を見つけたデータ。日本語は句読点などの記号も 1 語と数え、英語の生成文に使った文字は a〜z だけ |
| `books_and_laws.json` | 本 20 冊と法律 5 本。4.3 の式を検証したデータ。頻度スペクトルは 1〜10 回の部分だけを保存 |
| `zipf_tables.json` | Zipf の法則の形をした人工の表（4.4） |
| `voynich.json` | ヴォイニッチ手稿（書き起こし RF1b-er）の原文と生成文。`other_ways_of_cutting` は語の切り方を変えた場合、`merged glyphs` は ch や sh などを 1 文字と数えた場合 |
| `voynich_transliterations.json` | ヴォイニッチ手稿の書き起こし 8 ファイルの δ（3 万語と 1 万語）。3 万語に届くのは論文で使った 7 ファイル。`GC2a-n` は文字の数え方が 2 通りあり、論文の値は `alnum` のほう |
| `codex_seraphinianus.json` | コデックス・セラフィニアヌスの書き起こしの原文と生成文 |

## 元の文章の出典

- **新約聖書**：[BibleNLP の eBible コーパス](https://github.com/BibleNLP/ebible)（元は [eBible.org](https://ebible.org)）と [100 言語の聖書コーパス](https://github.com/christos-c/bible-corpus)。`license_listed` は eBible.org などに表示されていたライセンスです（確認した記録がないものは `null`）。`nhe-nheNT`、`qub-qub`、`quc-qucNNT` の著作権は Wycliffe Bible Translators, Inc. にあります。ほかの本の権利者は配布元の各ページで確認できます。
- **英語 20 作品**：[Standard Ebooks](https://standardebooks.org)
- **日本語 20 作品**：[青空文庫](https://www.aozora.gr.jp)
- **本 20 冊**：[Project Gutenberg](https://www.gutenberg.org)
- **法律**：[e-Gov 法令検索](https://laws.e-gov.go.jp)（デジタル庁）
- **ヴォイニッチ手稿**：R. Zandbergen 氏のサイト [voynich.nu](https://voynich.nu) で公開されている書き起こし
- **コデックス・セラフィニアヌス**：M. Ponzi 氏の書き起こし（codex_seraphinianus_ocr、コミット 6bc7c93）。許可を得て使用しました
