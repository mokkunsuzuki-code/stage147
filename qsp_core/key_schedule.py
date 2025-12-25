# MIT License © 2025 Motohiro Suzuki
from __future__ import annotations

import struct
from dataclasses import dataclass

from qsp_core.hkdf import hkdf


@dataclass
class KeySchedule:
    """
    Stage146: Key Lifecycle / epoch rekey
      - epoch = 鍵世代
      - seq   = 鍵世代内のフレーム番号
      - nonce = 一意性が命（AES-GCM）
    """

    session_id: bytes          # 16 bytes
    initial_secret: bytes      # 32 bytes 想定（なければsha256などで整形）
    epoch: int = 1

    # rekey policy: Nフレームごとにepochを更新
    rekey_every_frames: int = 200

    def __post_init__(self) -> None:
        if not isinstance(self.session_id, (bytes, bytearray)) or len(self.session_id) != 16:
            raise ValueError("session_id must be 16 bytes")
        if not isinstance(self.initial_secret, (bytes, bytearray)) or len(self.initial_secret) < 16:
            raise ValueError("initial_secret must be bytes (>=16 bytes)")

    def _epoch_info(self, epoch: int) -> bytes:
        return b"QSP|AES-256-GCM|epoch|" + str(epoch).encode("ascii")

    def derive_aes_key(self, epoch: int) -> bytes:
        # HKDF: ikm=initial_secret, salt=session_id, info=epoch_info, len=32
        return hkdf(ikm=self.initial_secret, salt=self.session_id, info=self._epoch_info(epoch), length=32)

    def derive_nonce(self, epoch: int, seq: int) -> bytes:
        """
        nonce規則（Stage146で明文化）
          nonce(12) = session_id[0:4] || epoch(u32,be) || seq(u32,be)

        - 同一session_idで epoch または seq が変われば nonce は一意
        - epoch更新でnonce空間を再初期化できる
        """
        return self.session_id[:4] + struct.pack(">II", int(epoch), int(seq))

    def should_rekey(self, seq: int) -> bool:
        if self.rekey_every_frames <= 0:
            return False
        return (seq % self.rekey_every_frames) == 0

    def next_epoch(self) -> int:
        self.epoch += 1
        return self.epoch
