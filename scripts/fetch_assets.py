import hashlib
import json
import time
from pathlib import Path
from urllib.request import Request, urlopen

BASE_URL = "https://3ujuvemzulv2i.kimi.page/"
CHUNK_SIZE = 64 * 1024
ASSETS = [
  {"path": "assets/index-CM26ayR-.css", "sha256": "c977e6d9f51ec409a678f39e1c644b475d0e526b86408d6b70a2c46aa9de9602", "bytes": 102549},
  {"path": "assets/index-DBbZO1JN.js", "sha256": "a9d60b80bdd87b3f5dc6c3b4bc807423f119a243e815f00890f61b35211bd67a", "bytes": 327055},
  {"path": "brand/NV_gorizontal.svg", "sha256": "0cfc39e25cce4aa46cd0aaf54c7c3034e6ae2141f89c993790aaafd2d4792735", "bytes": 5690},
  {"path": "brand/NV_monogramma.svg", "sha256": "71cd8b9f1cfa65414401ca38903834bb39f9d14090b4c01c845f5cc3d30b277a", "bytes": 519},
  {"path": "brand/NV_znak_white.svg", "sha256": "57d5e98323399c1b42d32df6c19128e2d7f8046536d00f4c686842c644358ac2", "bytes": 12823},
  {"path": "fonts/manrope-400.ttf", "sha256": "ed335894f8d954263675f7e457bf657374d8b7be629be4dc43aef97c309ad3ae", "bytes": 96200},
  {"path": "fonts/manrope-600.ttf", "sha256": "68ed4be49ec7d32f07b42f9232dc01ca1df7a77be1d9b0731aac74db58235f34", "bytes": 96348},
  {"path": "fonts/manrope-700.ttf", "sha256": "ea1f264039fed13fd36e6d6f49fcae4fe7007def02cf2972b5c7f6d6f1349d06", "bytes": 96188},
  {"path": "fonts/manrope-800.ttf", "sha256": "a8291b05b2732801abdbbb6d06866c57431c3b990638462423e692151b5e0895", "bytes": 96816},
  {"path": "fonts/prata-400.ttf", "sha256": "6bab61b8b8df3f5a24df69c742f6495060b36aec686f37e534ff91a3bffe40ad", "bytes": 96016},
  {"path": "images/biokera-detail.webp", "sha256": "ae7250a1e61ebc8102e335182b31adf1e1a4eec58d06fca1dc8a5fdb0c913e30", "bytes": 128462},
  {"path": "images/biokera-room.webp", "sha256": "b61297d688a1e3b840ee2d7f1f46b3b2056da2e4473f628b8dd55100757aaf46", "bytes": 108922},
  {"path": "images/hero-biokera.webp", "sha256": "ecaa9c8e64aa020bbcb68f2db8d5cb162d5724671b27c092b0dfaf2a1797459c", "bytes": 104784},
  {"path": "images/hero-maxfit.webp", "sha256": "beda7539382f37e82714948ff5184f80ec5688ef6b0202b365195f2f11f2b1d6", "bytes": 118568},
  {"path": "images/hero-reception.webp", "sha256": "b5158e8cac88056aed6e888e9084064208278500ec6134ccf698fd3221be7bda", "bytes": 50780},
  {"path": "images/maxfit-room.webp", "sha256": "635a968193a5f52fff32d564e0dc02b60618f2dd730f2e7493161bfb6c978dc9", "bytes": 113020},
  {"path": "images/salon-host.webp", "sha256": "a61574fc338a5c03fd552338ee5a3a46f5ef2b158f14675d8cf414df81713436", "bytes": 116392},
  {"path": "images/salon-lounge.webp", "sha256": "2cbfd646c7cee7c92d805a02a0197a31600efb18a05e1a395e0f0cb814d78670", "bytes": 50490},
  {"path": "images/salon-wide.webp", "sha256": "4a51e911e312b2fb48807e1e894e57bcbcb6923346f4343d9559dca0c723f411", "bytes": 90896}
]


def download(asset):
    expected_size = asset["bytes"]
    for attempt in range(1, 4):
        try:
            chunks = []
            start = 0
            while start < expected_size:
                end = min(start + CHUNK_SIZE, expected_size) - 1
                request = Request(BASE_URL + asset["path"], headers={
                    "Range": f"bytes={start}-{end}",
                    "User-Agent": "curl/8.0",
                    "Accept-Encoding": "identity",
                })
                with urlopen(request, timeout=90) as response:
                    data = response.read()
                    status = response.status
                if status == 200:
                    chunks = [data]
                    break
                if status != 206 or not data:
                    raise RuntimeError(f"Unexpected status {status} for {asset['path']}")
                chunks.append(data)
                start += len(data)
            content = b"".join(chunks)
            if len(content) != expected_size:
                raise RuntimeError(f"Size mismatch for {asset['path']}: {len(content)} != {expected_size}")
            if hashlib.sha256(content).hexdigest() != asset["sha256"]:
                raise RuntimeError(f"SHA-256 mismatch for {asset['path']}")
            destination = Path(asset["path"])
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(content)
            print(f"OK {asset['path']} ({len(content)} bytes)", flush=True)
            return
        except Exception as error:
            print(f"Attempt {attempt} failed for {asset['path']}: {error}", flush=True)
            if attempt == 3:
                raise
            time.sleep(10)


for item in ASSETS:
    download(item)
print(json.dumps({"downloaded": len(ASSETS), "verified": True}))
