Stage147 – KeySource Variable QSP Protocol
概要

Stage147 は、QSP（Quantum-Safe Protocol）において
鍵供給源を可変化したプロトコル設計段階です。

暗号構成（SPHINCS+ / AES / HKDF）や通信仕様は Stage146 と完全互換であり、
鍵の取得元のみを抽象化しています。

特徴

🔐 Key lifecycle 管理（epoch / rekey）

🔄 KeySource 可変（OS / FILE / QKD / Stub）

🧩 プロトコル非依存の鍵設計

⚡ 非同期 client / server

ディレクトリ構成（主要）
stage147/
├─ api/
│  ├─ qsp_client_async.py
│  └─ qsp_server_async.py
├─ qsp_core/
│  ├─ key_source.py
│  ├─ key_manager.py
│  ├─ key_epoch.py
│  └─ ...
├─ diagnostics/
│  ├─ bench_runner.py
│  └─ fuzz_tester.py
├─ run_client147.py
├─ run_server147.py
├─ README.md
└─ LICENSE

実行方法
サーバー
python3 run_server147.py

クライアント
python3 run_client147.py

想定ユースケース

QKD研究プロトタイプ

ポスト量子暗号プロトコル設計

鍵管理・再鍵交換の検証

次世代 TLS/QUIC 研究用途

ライセンス

MIT License
© 2025 Motohiro Suzuki