import asyncio
import logging
import re
import time
from dataclasses import dataclass
from typing import Optional, List
from urllib.parse import urlparse

import httpx
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

logger = logging.getLogger(__name__)


@dataclass
class LolzCookie:
    """Dataclass representing Lolz challenge cookie"""

    name: str
    value: str
    domain: str
    path: str
    expires: int
    http_only: bool
    secure: bool
    same_site: str

    def __post_init__(self) -> None:
        """Validate cookie data."""
        if not self.name or not self.value:
            raise ValueError("Cookie name and value must be set")


class LolzSolver:
    """Solver for Lolz.live anti-bot challenges"""

    def __init__(self, debug: bool = False) -> None:
        """Initialize solver with given parameters"""

        self.debug = debug

        if debug:
            logging.basicConfig(level=logging.DEBUG)

    @staticmethod
    def _js_unpad(data: List[int]) -> List[int]:
        """Mimic the JS unpadBytesOut function"""

        length = len(data)
        if length > 16:
            vLN042 = 0
            v22 = -1
            vLN16 = 16

            start_index = length - 1
            end_index = length - 1 - 16

            for v23 in range(start_index, end_index - 1, -1):
                if v23 < 0:
                    break

                byte_val = data[v23]
                if byte_val <= vLN16:
                    if v22 == -1:
                        v22 = byte_val

                    if byte_val != v22:
                        vLN042 = 0
                        break

                    vLN042 += 1
                else:
                    break

                if vLN042 == v22:
                    break

            if vLN042 > 0:
                return data[:-vLN042]

        return data

    def _decrypt_aes_cbc(self, ciphertext_hex: str, key_hex: str, iv_hex: str) -> str:
        """Decrypt AES-CBC ciphertext"""

        key = bytes.fromhex(key_hex)
        iv = bytes.fromhex(iv_hex)
        ciphertext = bytes.fromhex(ciphertext_hex)

        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        plaintext_bytes = decryptor.update(ciphertext) + decryptor.finalize()

        plaintext_list = list(plaintext_bytes)
        unpadded_list = self._js_unpad(plaintext_list)

        return bytes(unpadded_list).hex()

    async def solve(self, url: str) -> Optional[LolzCookie]:
        """Solve Lolz challenge and return cookie object"""

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

        async with httpx.AsyncClient(headers=headers, follow_redirects=True) as client:
            try:
                logger.debug(f"Fetching {url}")
                response = await client.get(url)

                if "/_dfjs/b.js" not in response.text:
                    logger.debug("Challenge not found, maybe already accessible?")
                    return None

                match = re.search(
                    r'main\("([a-f0-9]+)",\s*"([a-f0-9]+)",\s*"([a-f0-9]+)"\)',
                    response.text,
                )

                if not match:
                    logger.error("Could not find main() call with arguments")
                    return None

                ciphertext, key, iv = match.groups()
                logger.debug(
                    f"Found challenge args: ciphertext={ciphertext}, key={key}, iv={iv}"
                )

                decrypted_value = self._decrypt_aes_cbc(ciphertext, key, iv)
                logger.debug(f"Decrypted cookie value: {decrypted_value}")

                parsed_url = urlparse(url)
                domain = parsed_url.netloc

                expires = int(time.time()) + 86400

                return LolzCookie(
                    name="__x",
                    value=decrypted_value,
                    domain=domain,
                    path="/",
                    expires=expires,
                    http_only=False,
                    secure=False,
                    same_site="Lax",
                )

            except Exception as e:
                logger.error(f"Error solving Lolz challenge: {e}")
                return None


if __name__ == "__main__":

    async def main():
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        )

        solver = LolzSolver(debug=True)
        target_url = "https://lolz.live/"
        cookies = await solver.solve(target_url)

        if cookies:
            print(f"Solved! Cookie: {cookies}")

            print("\nSuccess! Obtained cookie:")
            print(f"Name: {cookies.name}")
            print(f"Value: {cookies.value}")
            print(f"Domain: {cookies.domain}")
            print(f"Expires: {cookies.expires}")

            cookie_dict = {cookies.name: cookies.value}
            async with httpx.AsyncClient(cookies=cookie_dict) as client:
                response = await client.get(target_url)
                if "/_dfjs/b.js" not in response.text:
                    print("Success")
                else:
                    print("Failed")

                print(f"Access status: {response.status_code}")
        else:
            print("Failed to solve")

    asyncio.run(main())
