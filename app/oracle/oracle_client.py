import asyncio
import json
import os
import struct
from collections.abc import Sequence
from pathlib import Path

from solana.rpc.async_api import AsyncClient
from solana.rpc.types import TxOpts
from solders.instruction import AccountMeta, Instruction
from solders.keypair import Keypair
from solders.message import Message
from solders.pubkey import Pubkey
from solders.transaction import Transaction


def _load_dotenv() -> None:
    """
    Load ../.env (project root) into os.environ if it exists.
    """
    try:
        root = Path(__file__).resolve().parent.parent
        env_path = root / ".env"
    except Exception:
        return

    if not env_path.exists():
        return

    for line in env_path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if key and key not in os.environ:
            os.environ[key] = value

# Load .env immediately on import
_load_dotenv()

# ---------------------------------------------------------------------------
# Config & IDL
# ---------------------------------------------------------------------------

IDL_PATH = Path(__file__).resolve().parent.parent / "idl" / "oracle.json"
if not IDL_PATH.exists():
    raise FileNotFoundError(f"IDL file not found at {IDL_PATH}")

with IDL_PATH.open() as f:
    _IDL = json.load(f)

_PROGRAM_ID_STR = os.getenv("ORACLE_PROGRAM_ID") or _IDL.get("address")
if not _PROGRAM_ID_STR:
    raise RuntimeError("ORACLE_PROGRAM_ID is not set and IDL has no 'address' field")

PROGRAM_ID = Pubkey.from_string(_PROGRAM_ID_STR)
RPC_URL = os.getenv("SOLANA_RPC_URL", "https://api.devnet.solana.com")

# Get instruction discriminator from IDL
_INSTR_DISCRIMINATORS = {
    ix["name"]: bytes(ix["discriminator"]) for ix in _IDL["instructions"]
}

INIT_SCORE_GROUP_DISC = _INSTR_DISCRIMINATORS["init_score_group"]
UPDATE_SCORE_GROUP_DISC = _INSTR_DISCRIMINATORS["update_score_group"]
END_MATCH_DISC = _INSTR_DISCRIMINATORS["end_match"]
CLOSE_SCORE_GROUP_DISC = _INSTR_DISCRIMINATORS["close_score_group"]
INIT_GLOBAL_CONFIG_DISC = _INSTR_DISCRIMINATORS["init_global_config"]

# Seeds
GLOBAL_CONFIG_SEED = b"global-config"
SCORE_GROUP_SEED = b"score-group"

SYSTEM_PROGRAM_ID = Pubkey.from_string("11111111111111111111111111111111")

# ---------------------------------------------------------------------------
# Borsh helpers
# ---------------------------------------------------------------------------

def _u64_le(value: int) -> bytes:
    if value < 0 or value >= 1 << 64:
        raise ValueError("u64 value out of range")
    return struct.pack("<Q", int(value))


def _u8(value: int) -> bytes:
    if value < 0 or value >= 1 << 8:
        raise ValueError("u8 value out of range")
    return struct.pack("<B", int(value))


def _borsh_vec_u64(values: Sequence[int]) -> bytes:
    data = struct.pack("<I", len(values))  # u32 length
    for v in values:
        data += _u64_le(int(v))
    return data


def _borsh_bytes(data: bytes) -> bytes:
    # Borsh bytes = u32 length + raw bytes
    return struct.pack("<I", len(data)) + data

# ---------------------------------------------------------------------------
# PDA helpers
# ---------------------------------------------------------------------------

def get_global_config_pda() -> Pubkey:
    """PDA for GlobalConfig (seed: 'global-config')."""
    return Pubkey.find_program_address([GLOBAL_CONFIG_SEED], PROGRAM_ID)[0]


def get_score_group_pda(match_id: int) -> Pubkey:
    """
    PDA for ScoreGroup (seed: 'score-group' + match_id u64 LE).
    """
    match_bytes = _u64_le(int(match_id))
    return Pubkey.find_program_address([SCORE_GROUP_SEED, match_bytes], PROGRAM_ID)[0]

# ---------------------------------------------------------------------------
# Keypair helpers
# ---------------------------------------------------------------------------

def _load_payer() -> Keypair:
    """
    Load keypair oracle/validator from SOLANA_PRIVATE_KEY (JSON array of 64 numbers).
    .env format:

      SOLANA_PUBKEY=<base58 pubkey>         # optional, for verification
      SOLANA_PRIVATE_KEY=[12,34,...,99]    # JSON array of 64 elements

    This is the same format as Solana CLI's id.json file.
    """
    priv = os.getenv("SOLANA_PRIVATE_KEY")
    if not priv:
        raise RuntimeError("SOLANA_PRIVATE_KEY is not set in environment / .env")

    try:
        arr = json.loads(priv)
    except json.JSONDecodeError as e:
        raise RuntimeError(
            "SOLANA_PRIVATE_KEY must be a JSON array of 64 numbers. "
            "Example: [12,34,...,99]"
        ) from e

    if not isinstance(arr, list):
        raise RuntimeError("SOLANA_PRIVATE_KEY must be a JSON array, not a base58 string.")

    raw = bytes(arr)
    if len(raw) != 64:
        raise RuntimeError(
            f"SOLANA_PRIVATE_KEY decoded to {len(raw)} bytes, but Solana keypair must be 64 bytes."
        )

    payer = Keypair.from_bytes(raw)

    expected_pubkey = os.getenv("SOLANA_PUBKEY")
    if expected_pubkey:
        env_pk = Pubkey.from_string(expected_pubkey.strip())
        if env_pk != payer.pubkey():
            raise RuntimeError(
                f"SOLANA_PUBKEY ({env_pk}) does not match private key pubkey ({payer.pubkey()})"
            )

    return payer

# ---------------------------------------------------------------------------
# Core send helper
# ---------------------------------------------------------------------------

async def _send_instructions(instructions: Sequence[Instruction]) -> str:
    """
    Build Message + Transaction using solders, send via solana-py AsyncClient.
    """
    payer = _load_payer()

    async with AsyncClient(RPC_URL) as client:
        latest = await client.get_latest_blockhash()
        blockhash = latest.value.blockhash  # solders.hash.Hash

        msg = Message(list(instructions), payer.pubkey())
        tx = Transaction([payer], msg, blockhash)

        resp = await client.send_transaction(
            tx,
            opts=TxOpts(skip_preflight=False, preflight_commitment="confirmed"),
        )
        sig = str(resp.value)  # solders.signature.Signature
        return sig

# ---------------------------------------------------------------------------
# Instruction builders (low-level)
# ---------------------------------------------------------------------------

def _build_init_global_config_ix(admin: Pubkey, oracle_validator: Pubkey) -> Instruction:
    data = INIT_GLOBAL_CONFIG_DISC + bytes(admin) + bytes(oracle_validator)

    payer = _load_payer()
    global_config = get_global_config_pda()

    keys = [
        AccountMeta(payer.pubkey(), is_signer=True, is_writable=True),   # signer
        AccountMeta(global_config, is_signer=False, is_writable=True),   # global_config
        AccountMeta(SYSTEM_PROGRAM_ID, is_signer=False, is_writable=False),
    ]
    return Instruction(PROGRAM_ID, data, keys)


def _build_init_score_group_ix(
    match_id: int,
    first_score: int,
    start_timestamp: int,
) -> Instruction:
    data = (
        INIT_SCORE_GROUP_DISC
        + _u64_le(int(match_id))
        + _u8(int(first_score))
        + _u64_le(int(start_timestamp))
    )

    payer = _load_payer()
    global_config = get_global_config_pda()
    score_group = get_score_group_pda(match_id)

    keys = [
        AccountMeta(payer.pubkey(), is_signer=True, is_writable=True),   # validator
        AccountMeta(global_config, is_signer=False, is_writable=True),   # global_config
        AccountMeta(score_group, is_signer=False, is_writable=True),     # score_group
        AccountMeta(SYSTEM_PROGRAM_ID, is_signer=False, is_writable=False),
    ]
    return Instruction(PROGRAM_ID, data, keys)


def _build_update_score_group_ix(
    match_id: int,
    scores: Sequence[int],
    timestamps: Sequence[int],
) -> Instruction:
    if len(scores) != len(timestamps):
        raise ValueError("scores and timestamps must have the same length")

    scores_bytes = bytes(int(s) & 0xFF for s in scores)

    data = (
        UPDATE_SCORE_GROUP_DISC
        + _u64_le(int(match_id))
        + _borsh_bytes(scores_bytes)                     # bytes (Vec<u8>)
        + _borsh_vec_u64([int(ts) for ts in timestamps]) # Vec<u64>
    )

    payer = _load_payer()
    global_config = get_global_config_pda()
    score_group = get_score_group_pda(match_id)

    keys = [
        AccountMeta(payer.pubkey(), is_signer=True, is_writable=True),
        AccountMeta(global_config, is_signer=False, is_writable=True),
        AccountMeta(score_group, is_signer=False, is_writable=True),
    ]
    return Instruction(PROGRAM_ID, data, keys)


def _build_end_match_ix(match_id: int) -> Instruction:
    data = END_MATCH_DISC + _u64_le(int(match_id))

    payer = _load_payer()
    global_config = get_global_config_pda()
    score_group = get_score_group_pda(match_id)

    keys = [
        AccountMeta(payer.pubkey(), is_signer=True, is_writable=True),
        AccountMeta(global_config, is_signer=False, is_writable=False),
        AccountMeta(score_group, is_signer=False, is_writable=True),
    ]
    return Instruction(PROGRAM_ID, data, keys)


def _build_close_score_group_ix(match_id: int) -> Instruction:
    data = CLOSE_SCORE_GROUP_DISC

    payer = _load_payer()
    global_config = get_global_config_pda()
    score_group = get_score_group_pda(match_id)

    keys = [
        AccountMeta(payer.pubkey(), is_signer=True, is_writable=True),
        AccountMeta(global_config, is_signer=False, is_writable=False),
        AccountMeta(score_group, is_signer=False, is_writable=True),
    ]
    return Instruction(PROGRAM_ID, data, keys)

# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

async def init_global_config(admin_pubkey: str, oracle_validator_pubkey: str) -> str:
    """
    Initialize the global configuration for the oracle program.
    
    Args:
        admin_pubkey: Public key of the admin
        oracle_validator_pubkey: Public key of the oracle validator
        
    Returns:
        Transaction signature
    """
    admin = Pubkey.from_string(admin_pubkey)
    oracle_validator = Pubkey.from_string(oracle_validator_pubkey)
    ix = _build_init_global_config_ix(admin, oracle_validator)
    return await _send_instructions([ix])


async def init_score_group(match_id: int, first_score: int, start_timestamp: int) -> str:
    """
    Initialize a score group for a match.
    
    Args:
        match_id: Unique match identifier
        first_score: Initial score value
        start_timestamp: Unix timestamp when the match starts
        
    Returns:
        Transaction signature
    """
    ix = _build_init_score_group_ix(match_id, first_score, start_timestamp)
    return await _send_instructions([ix])


async def update_score_group(
    match_id: int,
    scores: Sequence[int],
    timestamps: Sequence[int],
) -> str:
    """
    Update scores for an ongoing match.
    
    Args:
        match_id: Match identifier
        scores: List of score values
        timestamps: List of corresponding timestamps
        
    Returns:
        Transaction signature
    """
    ix = _build_update_score_group_ix(match_id, scores, timestamps)
    return await _send_instructions([ix])


async def end_match(match_id: int) -> str:
    """
    Mark a match as ended.
    
    Args:
        match_id: Match identifier
        
    Returns:
        Transaction signature
    """
    ix = _build_end_match_ix(match_id)
    return await _send_instructions([ix])


async def close_score_group(match_id: int) -> str:
    """
    Close a score group and reclaim rent.
    
    Args:
        match_id: Match identifier
        
    Returns:
        Transaction signature
    """
    ix = _build_close_score_group_ix(match_id)
    return await _send_instructions([ix])


def get_program_id() -> Pubkey:
    """Get the oracle program ID."""
    return PROGRAM_ID


def get_payer_pubkey() -> Pubkey:
    """Get the payer's public key."""
    return _load_payer().pubkey()


def get_score_group_address(match_id: int) -> Pubkey:
    """
    Get the score group PDA for a given match.
    
    Args:
        match_id: Match identifier
        
    Returns:
        Score group PDA
    """
    return get_score_group_pda(match_id)


if __name__ == "__main__":
    async def _demo() -> None:
        print("Program ID:", get_program_id())
        print("Payer:", get_payer_pubkey())

    asyncio.run(_demo())
