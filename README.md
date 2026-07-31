# trade-report-generator

証券会社の約定履歴CSVを渡すだけで、勝率・プロフィットファクター・最大ドローダウン・資産曲線・月次損益をまとめた**1つのオフラインHTMLレポート**を自動生成するツールです。バックテストフレームワーク(strategyコードを書いて回すタイプ)とは違い、**すでに終わった手動トレードのCSVを事後分析する**用途に特化しています。

- 依存ライブラリなしの自己完結HTML（標準ライブラリのみで動作）
- 証券会社ごとにCSVの列名が違っても `--mapping` で吸収できる（[fx-chart-trade-viewer](https://github.com/beako737-jpg/fx-chart-trade-viewer)と同じ仕組み）
- レポートはブラウザで開くだけ、外部通信なし

## レポートに含まれる指標

- 総取引数／勝率／総損益／プロフィットファクター／平均利益／平均損失／最大ドローダウン
- 資産曲線（累積損益の推移、ホバーで日時と数値を確認可能）
- 月次損益ヒートマップ（月ごとの損益・取引数・勝率）
- 全取引の一覧テーブル（開閉式）

## クイックスタート（サンプルデータ）

```bash
python analyze_trades.py --csv sample_data/sample_trades.csv --out sample_data/sample_report_data.json
python build_report_html.py --data sample_data/sample_report_data.json --template template.html --out demo.html
```

`demo.html` をブラウザで開くとレポートが表示されます。

## 自分のデータで使う

1. 証券会社から約定履歴CSVをダウンロード
2. `python analyze_trades.py --csv your_trades.csv --out report_data.json`
   - デフォルトの列名は `約定番号 / 日時 / 通貨ペア / 売買 / 数量 / 約定価格 / 決済価格 / 損益 / pips`。違う場合は `--mapping mapping.json` で上書き可能。
   - 複数通貨ペアが混在している場合は `--symbol USD/JPY` で絞り込めます。
3. `python build_report_html.py --data report_data.json --out my_report.html`

## ライセンス

MIT License（`LICENSE` 参照）

## 免責事項

このツールは取引記録の集計・可視化を補助するもので、投資助言ではありません。
