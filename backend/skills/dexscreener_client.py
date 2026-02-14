from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

import aiohttp

DEX_BASE = "https://api.dexscreener.com/latest"


@dataclass
class DexPair:
    chain_id: str
    dex_id: str
    pair_address: str
    base_symbol: str
    quote_symbol: str
    price_usd: Optional[float]
    liquidity_usd: float
    volume_h24: float
    volume_h1: float
    price_change_h1: float
    age_minutes: Optional[float]
    url: Optional[str]
    raw: Dict[str, Any]


class DexScreenerClient:
    """
    Safe, fast-ish DexScreener client:
      - persistent aiohttp session (no per-request session creation)
      - global throttle to avoid hammering the API
      - bounded concurrency for multi-query pulls
      - soft retries on transient errors (429/5xx)
      - optional chain allowlist filtering (with alias normalization)
      - token-address endpoints for reliable ETH/BSC universes
      - curated trade universe: prefer NEW pairs, never stall at zero (auto-widen window)
    """

    CHAIN_ALIASES: Dict[str, str] = {
        "eth": "ethereum",
        "mainnet": "ethereum",
        "bnb": "bsc",
        "binance": "bsc",
        "binance-smart-chain": "bsc",
    }

    # Core token addresses per chain (used to pull pairs reliably via /dex/tokens/<addr>)
    # NOTE: keep these as canonical contract addresses for each chain.
    TOKEN_ADDRESSES: Dict[str, Dict[str, str]] = {
        "ethereum": {
            "WETH": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",
            "WBTC": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599",
            "USDC": "0xA0b86991c6218b36c1d19d4a2e9eb0ce3606eb48",
            "USDT": "0xdAC17F958D2ee523a2206206994597C13D831ec7",
            "DAI":  "0x6B175474E89094C44Da98b954EedeAC495271d0F",
        },
        "bsc": {
            "WBNB": "0xbb4CdB9CBd36B01bD1cBaEBF2De08d9173bc095c",
            "BUSD": "0xe9e7cea3dedca5984780bafc599bd69add087d56",
            "USDC": "0x8ac76a51cc950d9822d68b83fe1ad97b32cd580d",
            "USDT": "0x55d398326f99059ff775485246999027b3197955",
            # Optional / alt:
            # "WETH": "0x2170Ed0880ac9A755fd29B2688956BD959F933F8",
            # "WBTC": "0x7130d2A12B9BCbFAe4f2634d864A1Ee1Ce3Ead9c",
        },
    }

    def __init__(
        self,
        *,
        min_interval_sec: float = 1.2,
        timeout_sec: float = 12.0,
        max_concurrency: int = 6,
        max_retries: int = 2,
    ):
        self.min_interval_sec = float(min_interval_sec)
        self.timeout_sec = float(timeout_sec)
        self.max_concurrency = int(max_concurrency)
        self.max_retries = int(max_retries)

        self._last_call = 0.0
        self._throttle_lock = asyncio.Lock()
        self._session: Optional[aiohttp.ClientSession] = None
        self._sem = asyncio.Semaphore(self.max_concurrency)

        # Optional: expose last universe stats for debugging
        self.last_universe_stats: Dict[str, Any] = {}

    # -------- lifecycle --------

    async def startup(self) -> None:
        if self._session and not self._session.closed:
            return
        timeout = aiohttp.ClientTimeout(total=self.timeout_sec)
        connector = aiohttp.TCPConnector(limit=20, ttl_dns_cache=300)
        self._session = aiohttp.ClientSession(timeout=timeout, connector=connector)

    async def close(self) -> None:
        if self._session and not self._session.closed:
            await self._session.close()
        self._session = None

    # -------- helpers --------

    def _norm_chain(self, chain: str) -> str:
        c = (chain or "").strip().lower()
        return self.CHAIN_ALIASES.get(c, c)

    def _norm_chain_allowlist(self, allow: Optional[Iterable[str]]) -> Optional[Set[str]]:
        if not allow:
            return None
        return {self._norm_chain(str(x)) for x in allow if str(x).strip()}

    async def _throttle(self) -> None:
        async with self._throttle_lock:
            now = time.time()
            elapsed = now - self._last_call
            if elapsed < self.min_interval_sec:
                await asyncio.sleep(self.min_interval_sec - elapsed)
            self._last_call = time.time()

    async def _get_json(self, url: str, params: Dict[str, Any]) -> Dict[str, Any]:
        if not self._session or self._session.closed:
            await self.startup()

        async with self._sem:
            await self._throttle()

            last_err: Optional[Exception] = None
            for attempt in range(self.max_retries + 1):
                try:
                    assert self._session is not None
                    async with self._session.get(url, params=params) as resp:
                        if resp.status in (429, 500, 502, 503, 504):
                            text = await resp.text()
                            raise RuntimeError(f"DexScreener transient HTTP {resp.status}: {text[:200]}")
                        resp.raise_for_status()
                        return await resp.json()
                except Exception as e:
                    last_err = e
                    if attempt < self.max_retries:
                        await asyncio.sleep(0.25 * (attempt + 1))
                        continue
                    break

            raise last_err or RuntimeError("DexScreener request failed")

    def _parse_pairs(
        self,
        data: Dict[str, Any],
        *,
        chain_allowlist: Optional[Set[str]] = None,
    ) -> List[DexPair]:
        pairs = data.get("pairs", []) or []
        out: List[DexPair] = []

        for p in pairs:
            try:
                chain_id = str(p.get("chainId") or "").strip().lower()
                if chain_allowlist and chain_id not in chain_allowlist:
                    continue

                dex_id = str(p.get("dexId") or "")
                pair_address = str(p.get("pairAddress") or "")

                base = p.get("baseToken") or {}
                quote = p.get("quoteToken") or {}
                base_symbol = str(base.get("symbol") or "")
                quote_symbol = str(quote.get("symbol") or "")

                price_usd = p.get("priceUsd")
                price_usd_f = float(price_usd) if price_usd is not None else None

                liq = p.get("liquidity") or {}
                liquidity_usd = float(liq.get("usd") or 0.0)

                vol = p.get("volume") or {}
                volume_h24 = float(vol.get("h24") or 0.0)
                volume_h1 = float(vol.get("h1") or 0.0)

                pc = p.get("priceChange") or {}
                price_change_h1 = float(pc.get("h1") or 0.0)

                created_ms = p.get("pairCreatedAt")
                age_minutes = None
                if created_ms:
                    age_minutes = (time.time() * 1000 - float(created_ms)) / 60000.0

                out.append(
                    DexPair(
                        chain_id=chain_id,
                        dex_id=dex_id,
                        pair_address=pair_address,
                        base_symbol=base_symbol,
                        quote_symbol=quote_symbol,
                        price_usd=price_usd_f,
                        liquidity_usd=liquidity_usd,
                        volume_h24=volume_h24,
                        volume_h1=volume_h1,
                        price_change_h1=price_change_h1,
                        age_minutes=age_minutes,
                        url=p.get("url"),
                        raw=p,
                    )
                )
            except Exception:
                continue

        return out

    def _dedupe(self, pairs: List[DexPair]) -> List[DexPair]:
        seen: Set[Tuple[str, str]] = set()
        out: List[DexPair] = []
        for p in pairs:
            k = (p.chain_id, p.pair_address)
            if not p.chain_id or not p.pair_address:
                continue
            if k in seen:
                continue
            seen.add(k)
            out.append(p)
        return out

    # -------- endpoints --------

    async def search_pairs(
        self,
        *,
        query: str,
        chain_allowlist: Optional[Iterable[str]] = None,
    ) -> List[DexPair]:
        allow = self._norm_chain_allowlist(chain_allowlist)
        url = f"{DEX_BASE}/dex/search"
        data = await self._get_json(url, params={"q": query})
        return self._parse_pairs(data, chain_allowlist=allow)

    async def search_pairs_multi(
        self,
        *,
        queries: Sequence[str],
        chain_allowlist: Optional[Iterable[str]] = None,
        dedupe: bool = True,
    ) -> List[DexPair]:
        allow = self._norm_chain_allowlist(chain_allowlist)

        tasks = [self.search_pairs(query=q, chain_allowlist=allow) for q in queries]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        merged: List[DexPair] = []
        for r in results:
            if isinstance(r, Exception):
                continue
            merged.extend(r)

        return self._dedupe(merged) if dedupe else merged

    async def get_pairs_by_token_address(
        self,
        *,
        token_address: str,
        chain_allowlist: Optional[Iterable[str]] = None,
    ) -> List[DexPair]:
        """
        Uses: /latest/dex/tokens/<tokenAddress>
        This is the most reliable way to get ETH/BSC pairs for known core tokens.
        """
        allow = self._norm_chain_allowlist(chain_allowlist)

        token_address = (token_address or "").strip()
        if not token_address:
            return []

        url = f"{DEX_BASE}/dex/tokens/{token_address}"
        data = await self._get_json(url, params={})
        return self._parse_pairs(data, chain_allowlist=allow)

    # -------- curated pull --------

    async def pull_trade_universe(
        self,
        *,
        chain_allowlist: Optional[Iterable[str]],
        max_new_age_minutes: float = 180.0,
        min_liquidity_usd: float = 10_000.0,
        min_volume_h24_usd: float = 5_000.0,
        min_volume_h1_usd: float = 0.0,  # default OFF because h1 can be missing/0
        legacy_symbols: Sequence[str] = ("WETH", "WBTC"),
        max_results: int = 250,
        supplement_with_search: bool = True,
        max_legacy_pairs: int = 2,
    ) -> List[DexPair]:
        """
        Deterministic pull:
          1) Pull pairs from token endpoints for core tokens on enabled chains (ETH/BSC).
          2) Optionally supplement with /search queries (best-effort).
          3) Filter & rank.
          4) Prefer strict "new" window, but auto-widen to avoid going to zero.
          5) Keep up to N legacy pairs (defaults to 2).
        """
        allow = self._norm_chain_allowlist(chain_allowlist)

        # Step 1: token-address pulls (reliable)
        token_tasks: List[asyncio.Task] = []
        if allow:
            for chain in allow:
                addr_map = self.TOKEN_ADDRESSES.get(chain, {})
                for _sym, addr in addr_map.items():
                    token_tasks.append(
                        asyncio.create_task(
                            self.get_pairs_by_token_address(
                                token_address=addr,
                                chain_allowlist=allow,
                            )
                        )
                    )

        token_pairs: List[DexPair] = []
        if token_tasks:
            token_results = await asyncio.gather(*token_tasks, return_exceptions=True)
            for r in token_results:
                if isinstance(r, Exception):
                    continue
                token_pairs.extend(r)

        # Step 2: optional supplement via /search (best-effort)
        search_pairs: List[DexPair] = []
        if supplement_with_search:
            queries = [
                "WETH USDC",
                "WETH USDT",
                "WBTC USDC",
                "WBTC USDT",
                "WBNB USDT",
                "WBNB USDC",
            ]
            search_pairs = await self.search_pairs_multi(
                queries=queries,
                chain_allowlist=allow,
                dedupe=True,
            )

        pairs = self._dedupe(token_pairs + search_pairs)

        legacy_set = {s.strip().upper() for s in legacy_symbols if s and s.strip()}

        stats: Dict[str, Any] = {
            "fetched": len(pairs),
            "sources": {
                "token_pairs": len(self._dedupe(token_pairs)),
                "search_pairs": len(search_pairs),
            },
            "rejects": {"liq": 0, "vol24": 0, "vol1": 0, "age": 0},
            "age_window_used_minutes": None,
            "kept": 0,
        }

        def _curate_with_age_limit(age_limit_minutes: float) -> List[DexPair]:
            curated_local: List[DexPair] = []
            local_rejects = {"liq": 0, "vol24": 0, "vol1": 0, "age": 0}

            for p in pairs:
                if p.liquidity_usd < float(min_liquidity_usd):
                    local_rejects["liq"] += 1
                    continue

                if p.volume_h24 < float(min_volume_h24_usd):
                    local_rejects["vol24"] += 1
                    continue

                if float(min_volume_h1_usd) > 0.0 and p.volume_h1 < float(min_volume_h1_usd):
                    local_rejects["vol1"] += 1
                    continue

                sym = (p.base_symbol or "").strip().upper()
                is_legacy = sym in legacy_set

                age = float(p.age_minutes) if p.age_minutes is not None else 9e12
                is_new = age <= float(age_limit_minutes)

                if not (is_new or is_legacy):
                    local_rejects["age"] += 1
                    continue

                curated_local.append(p)

            # push rejects for visibility (roughly from the last attempted window)
            stats["rejects"] = local_rejects

            curated_local.sort(
                key=lambda p: (
                    -(p.volume_h1 / max(p.liquidity_usd, 1.0)),
                    -(p.volume_h24 / max(p.liquidity_usd, 1.0)),
                    float(p.age_minutes or 9e12),
                )
            )
            return curated_local[: int(max_results)]

        # Step 3: Prefer strict "new", but widen if empty
        age_windows = [float(max_new_age_minutes), 360.0, 1440.0]  # strict -> 6h -> 24h
        curated: List[DexPair] = []
        for w in age_windows:
            curated = _curate_with_age_limit(w)
            if curated:
                stats["age_window_used_minutes"] = w
                break

        # Step 4: cap legacy pairs to max_legacy_pairs
        if legacy_set and max_legacy_pairs is not None and int(max_legacy_pairs) >= 0:
            legacy_pairs = [p for p in curated if (p.base_symbol or "").strip().upper() in legacy_set]
            non_legacy = [p for p in curated if p not in legacy_pairs]
            curated = non_legacy + legacy_pairs[: int(max_legacy_pairs)]

        stats["kept"] = len(curated)
        self.last_universe_stats = stats
        return curated
