import json
import os
import struct
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Sequence

from dotenv import load_dotenv
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.async_api import AsyncClient
from solana.rpc.types import TxOpts
from solana.system_program import SYS_PROGRAM_ID
from solana.transaction import AccountMeta, Transaction, TransactionInstruction

# Load .env ngay khi import
load_dotenv()


def load_keypair_from_env() -> Keypair:
    """
    Đọc PRIVATE_KEY từ .env:

      SOLANA_PRIVATE_KEY=[..64 số..]

    Đây là đúng format file keypair JSON của Solana CLI.
    """
    raw = os.getenv("SOLANA_PRIVATE_KEY")
    if not raw:
        raise RuntimeError("Thiếu SOLANA_PRIVATE_KEY trong .env")

    arr = json.loads(raw)
    if not isinstance(arr, list):
        raise ValueError("SOLANA_PRIVATE_KEY phải là JSON array 64 số.")

    buf = bytes(arr)
    if len(buf) != 64:
        raise ValueError("SOLANA_PRIVATE_KEY phải là 64 bytes (Solana keypair).")

    # solana.Keypair.from_secret_key nhận 64 bytes (32 secret + 32 pubkey)
    return Keypair.from_secret_key(buf)


def load_idl() -> Dict[str, Any]:
    """
    Đọc oracle.json nằm cùng folder với file này.
    """
    idl_path = Path(__file__).with_name("oracle.json")
    if not idl_path.exists():
        raise FileNotFoundError(f"Không tìm thấy IDL tại {idl_path}")
    return json.loads(idl_path.read_text())


def encode_u8(v: int) -> bytes:
    return struct.pack("<B", v)


def encode_u64(v: int) -> bytes:
    return struct.pack("<Q", v)


def encode_vec_u8(values: Sequence[int]) -> bytes:
    return struct.pack("<I", len(values)) + bytes(values)


def encode_vec_u64(values: Sequence[int]) -> bytes:
    return struct.pack("<I", len(values)) + b"".join(struct.pack("<Q", int(x)) for x in values)


@dataclass
class OracleClient:
    rpc: AsyncClient
    program_id: PublicKey
    payer: Keypair
    idl: Dict[str, Any]
    discriminators: Dict[str, bytes]

    @classmethod
    async def from_env(cls) -> "OracleClient":
        rpc_url = os.getenv("SOLANA_RPC_URL", "https://api.devnet.solana.com")
        program_id_str = os.getenv(
            "ORACLE_PROGRAM_ID",
            "4gh2quPxDSyQx39GPSfU86rGcg6gcygux4dUZhD9aC9n",
        )
        program_id = PublicKey(program_id_str)

        payer = load_keypair_from_env()
        rpc = AsyncClient(rpc_url)

        idl = load_idl()
        discr_map: Dict[str, bytes] = {}
        for ix in idl.get("instructions", []):
            name = ix["name"]
            discr_map[name] = bytes(ix["discriminator"])

        return cls(rpc=rpc, program_id=program_id, payer=payer, idl=idl, discriminators=discr_map)

    async def close(self) -> None:
        await self.rpc.close()

    # ---------- PDA helpers ----------

    def global_config_pda(self) -> PublicKey:
        """
        PDA global_config: seeds = ["global-config"]
        """
        seed = b"global-config"
        pda, _bump = PublicKey.find_program_address([seed], self.program_id)
        return pda

    def score_group_pda(self, match_id: int) -> PublicKey:
        """
        PDA score_group: seeds = ["score-group", match_id (u64 LE)]
        Giống hệt getPdaOracle(SCORE_GROUP_SEED, new BN(matchId)) bên TS.
        """
        seed1 = b"score-group"
        seed2 = int(match_id).to_bytes(8, "little", signed=False)
        pda, _bump = PublicKey.find_program_address([seed1, seed2], self.program_id)
        return pda

    # ---------- internal send helper ----------

    async def _send_ix(self, ix: TransactionInstruction) -> str:
        tx = Transaction()
        tx.add(ix)
        # opts: confirm luôn
        resp = await self.rpc.send_transaction(
            tx,
            self.payer,
            opts=TxOpts(skip_preflight=False, preflight_commitment="confirmed"),
        )
        # solana-py trả về dict kiểu {"result": "<signature>", ...}
        sig = resp["result"]
        return sig

    # ---------- encode data từ IDL ----------

    def _disc(self, name: str) -> bytes:
        if name not in self.discriminators:
            raise KeyError(f"Không tìm thấy discriminator cho instruction '{name}' trong IDL")
        return self.discriminators[name]

    # ---------- PUBLIC API ----------

    async def init_score_group(
        self,
        match_id: int,
        first_score: int,
        start_timestamp: int,
    ) -> str:
        """
        Gọi instruction `init_score_group(match_id: u64, first_score: u8, start_timestamp: u64)`.

        Mapping IDL:
          data = discriminator(init_score_group)
               + u64(match_id)
               + u8(first_score)
               + u64(start_timestamp)

        Accounts (theo IDL):
          0. [signer, writable] validator
          1. [writable]        global_config (PDA "global-config")
          2. [writable]        score_group   (PDA "score-group" + match_id)
          3. []                system_program
        """
        if not (0 <= first_score <= 255):
            raise ValueError("first_score phải trong khoảng 0..255 (u8).")

        data = (
            self._disc("init_score_group")
            + encode_u64(match_id)
            + encode_u8(first_score)
            + encode_u64(start_timestamp)
        )

        validator = self.payer.public_key
        global_config = self.global_config_pda()
        score_group = self.score_group_pda(match_id)

        keys = [
            AccountMeta(pubkey=validator, is_signer=True, is_writable=True),
            AccountMeta(pubkey=global_config, is_signer=False, is_writable=True),
            AccountMeta(pubkey=score_group, is_signer=False, is_writable=True),
            AccountMeta(pubkey=SYS_PROGRAM_ID, is_signer=False, is_writable=False),
        ]

        ix = TransactionInstruction(
            keys=keys,
            program_id=self.program_id,
            data=data,
        )
        return await self._send_ix(ix)

    async def update_score_group(
        self,
        match_id: int,
        scores: Sequence[int],
        timestamps: Sequence[int],
    ) -> str:
        """
        Gọi instruction:
          update_score_group(
            match_id: u64,
            scores: bytes,        // Borsh: Vec<u8>
            timestamp: Vec<u64>,
          )

        Borsh:
          data = discr
               + u64(match_id)
               + vec<u8>(scores)
               + vec<u64>(timestamps)

        Accounts:
          0. [signer, writable] validator
          1. [writable]        global_config (PDA)
          2. [writable]        score_group   (PDA)
        """
        if len(scores) != len(timestamps):
            raise ValueError("scores và timestamps phải cùng độ dài.")
        if not scores:
            raise ValueError("scores rỗng.")

        for s in scores:
            if not (0 <= s <= 255):
                raise ValueError("Mỗi phần tử scores phải trong 0..255 (u8).")

        # theo yêu cầu BE: timestamps trong mỗi batch phải +1 đều
        for i in range(len(timestamps) - 1):
            if int(timestamps[i + 1]) != int(timestamps[i]) + 1:
                raise ValueError(
                    f"Timestamps trong batch phải tăng đều 1 đơn vị. "
                    f"t[{i}]={timestamps[i]}, t[{i+1}]={timestamps[i+1]}"
                )

        data = (
            self._disc("update_score_group")
            + encode_u64(match_id)
            + encode_vec_u8(scores)
            + encode_vec_u64(timestamps)
        )

        validator = self.payer.public_key
        global_config = self.global_config_pda()
        score_group = self.score_group_pda(match_id)

        keys = [
            AccountMeta(pubkey=validator, is_signer=True, is_writable=True),
            AccountMeta(pubkey=global_config, is_signer=False, is_writable=True),
            AccountMeta(pubkey=score_group, is_signer=False, is_writable=True),
        ]

        ix = TransactionInstruction(
            keys=keys,
            program_id=self.program_id,
            data=data,
        )
        return await self._send_ix(ix)

    async def end_match(self, match_id: int) -> str:
        """
        end_match(match_id: u64)

        Accounts:
          0. [signer, writable] validator
          1. [writable]        global_config (PDA)
          2. [writable]        score_group   (PDA)
        """
        data = self._disc("end_match") + encode_u64(match_id)

        validator = self.payer.public_key
        global_config = self.global_config_pda()
        score_group = self.score_group_pda(match_id)

        keys = [
            AccountMeta(pubkey=validator, is_signer=True, is_writable=True),
            AccountMeta(pubkey=global_config, is_signer=False, is_writable=True),
            AccountMeta(pubkey=score_group, is_signer=False, is_writable=True),
        ]

        ix = TransactionInstruction(
            keys=keys,
            program_id=self.program_id,
            data=data,
        )
        return await self._send_ix(ix)

    async def close_score_group(self, match_id: int) -> str:
        """
        close_score_group()

        Accounts:
          0. [signer, writable] signer (validator)
          1. []                 global_config (PDA)
          2. [writable]         score_group   (PDA)
        """
        data = self._disc("close_score_group")

        signer = self.payer.public_key
        global_config = self.global_config_pda()
        score_group = self.score_group_pda(match_id)

        keys = [
            AccountMeta(pubkey=signer, is_signer=True, is_writable=True),
            AccountMeta(pubkey=global_config, is_signer=False, is_writable=False),
            AccountMeta(pubkey=score_group, is_signer=False, is_writable=True),
        ]

        ix = TransactionInstruction(
            keys=keys,
            program_id=self.program_id,
            data=data,
        )
        return await self._send_ix(ix)
