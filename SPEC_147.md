📘 Stage147 SPEC

MIT License © 2025 Motohiro Suzuki

Stage147: KeySource Abstraction & Variability
概要

Stage147 は、Stage146 で完成した key lifecycle 管理（epoch / rekey） を保持したまま、
鍵供給源（KeySource）を可変化・抽象化 する段階である。

本段階では 通信プロトコルの wire 仕様・暗号構成は一切変更しない。
変更対象は 鍵が「どこから来るか」 に限定される。

目的（Purpose）

Key lifecycle を壊さずに KeySource を差し替え可能にする

QKD / FILE / PRNG / OS RNG を同一プロトコル上で扱える構造を作る

将来の 実QKD接続 を見据えた「差し込み口」を確立する

スコープ（In Scope）

KeySource 抽象化

epoch / rekey との完全互換

Stage146 プロトコルとの wire-level 互換性維持

非同期 client / server 動作

スコープ外（Out of Scope）

QKD 実機接続

鍵配送ネットワーク設計

鍵枯渇時の運用ポリシー（後続段階）

KeySource 設計
抽象インターフェース
KeySource
 ├─ next_key()
 ├─ has_key()
 └─ info()

想定実装

OS Random（デフォルト）

PRNG

FILE（QKDログ / 事前共有鍵）

QKD Stub（テスト用）

👉 KeyManager / KeyPool / KeyEpoch には一切変更なし

セキュリティ設計上の意義

鍵供給源と暗号処理を完全分離

QKD を「特殊実装」ではなく「通常部品」として扱える

暗号プロトコルの将来互換性を保証

到達点（達成事項）

Key lifecycle（epoch / rekey）を保ったまま KeySource を差し替え可能

Stage146 と wire-level 完全互換

ベンチ / fuzz による耐性確認済み