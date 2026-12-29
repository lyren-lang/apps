import hashlib
import os
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

LHASH = Path(os.environ.get("LYREN_APPS_BIN", ".work/bin")).resolve() / "lhash"


def sha_line(data, name="-"):
    return f"{hashlib.sha256(data).hexdigest()}  {name}\n".encode()


class HashTests(unittest.TestCase):
    def invoke(self, *args, data=b"", cwd=None, status=0):
        result = subprocess.run(
            [LHASH, *args],
            input=data,
            capture_output=True,
            cwd=cwd,
            timeout=15,
            check=False,
        )
        self.assertEqual(result.returncode, status, result.stderr)
        if status:
            self.assertTrue(result.stderr)
        else:
            self.assertEqual(result.stderr, b"")
        return result.stdout

    def test_sha256_vectors(self):
        for data in (b"", b"abc", b"a" * 1_000_000, bytes(range(256))):
            with self.subTest(size=len(data)):
                self.assertEqual(self.invoke("--sha256", data=data), sha_line(data))

    def test_padding_and_buffer_boundaries(self):
        for n in (
            1,
            55,
            56,
            57,
            63,
            64,
            65,
            119,
            120,
            65527,
            65528,
            65535,
            65536,
            65537,
            131072,
        ):
            with self.subTest(size=n):
                data = (bytes(range(256)) * (1 + n // 256))[:n]
                self.assertEqual(
                    self.invoke("--sha256", "-", data=data), sha_line(data)
                )

    def test_sha256_distinct_words_across_blocks(self):
        data = b"".join((i * 0x10203).to_bytes(4, "big") for i in range(64))
        for n in (127, 128, 129, 191, 192, 193, 256):
            with self.subTest(size=n):
                self.assertEqual(
                    self.invoke("--sha256", data=data[:n]), sha_line(data[:n])
                )

    def test_message_word_order(self):
        block = b"".join((i * 0x1020304).to_bytes(4, "little") for i in range(1, 17))
        # b3sum on a full block, a partial next block and a tree with a short leaf.
        for n, digest in (
            (64, "b4320130deb254a47f84588bbdcbdff8b0b1c1fce64ba09eba54c9442849a315"),
            (65, "70543539011e5132e3554e7db320392fefb4ad1743cc7b054f1d7465298f7a6e"),
            (3073, "942f46e08dec2292287a9a419ea45acc64b9fd3fd0861232ca7c31a2049b7339"),
        ):
            with self.subTest(size=n):
                data = (block * (n // len(block) + 1))[:n]
                self.assertEqual(self.invoke(data=data), f"{digest}  -\n".encode())
                self.assertEqual(self.invoke("--sha256", data=data), sha_line(data))

    def test_blake3_vectors(self):
        vectors = {
            0: "af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262",
            15: "163475fc98871015d19097d29536653bdeac6a9c3a18ad4b3a629cfaa1bbf32e",
            16: "a6a492965517a830cb75fdb713465aa465f2f098233896fea44c1d98268bf9e3",
            17: "8462aa7be93b09fda7b93cf9f9cddb703f6dd2cc0c8edd5f9eee092edf8abf0c",
            31: "bda80c7fe2db38be6387b35c870bd7728d67b7b6cc5eb9b0e5c7dcb21ea754c2",
            32: "e528e95798037df410543d9f31e396ecdd458d71b157d6014398bae32fb56c65",
            33: "4f4e6c1dffd3a6c9959876d15aa96b5fb0da8632b995f6ca2e30503f2829fa29",
            63: "e9bc37a594daad83be9470df7f7b3798297c3d834ce80ba85d6e207627b7db7b",
            64: "4eed7141ea4a5cd4b788606bd23f46e212af9cacebacdc7d1f4c6dc7f2511b98",
            65: "de1e5fa0be70df6d2be8fffd0e99ceaa8eb6e8c93a63f2d8d1c30ecb6b263dee",
            194: "0e5c8cac8661288121e31c8576c1dc7765a055cb1a21cc0def66bbf94884b656",
            195: "ad97e546639135f721261973986fe2a90bcef187c47225f78808b59be6ecaa9e",
            196: "1d51a3902c7c4c164d2868e468a3c8bc5668291cce4d8be97c419710835d470c",
            1023: "10108970eeda3eb932baac1428c7a2163b0e924c9a9e25b35bba72b28f70bd11",
            1024: "42214739f095a406f3fc83deb889744ac00df831c10daa55189b5d121c855af7",
            1025: "d00278ae47eb27b34faecf67b4fe263f82d5412916c1ffd97c8cb7fb814b8444",
            2048: "e776b6028c7cd22a4d0ba182a8bf62205d2ef576467e838ed6f2529b85fba24a",
            3072: "b98cb0ff3623be03326b373de6b9095218513e64f1ee2edd2525c7ad1e5cffd2",
            8192: "aae792484c8efe4f19e2ca7d371d8c467ffb10748d8a5a1ae579948f718a2a63",
            65535: "de7d0f4c044c56f56e0c5f7ab247be9491c4520e8688f0f0d25406f46fdfbd03",
            65536: "68d647e619a930e7b1082f74f334b0c65a315725569bdc123f0ee11881717bfe",
            65537: "7c99f9840a73dfcb6e5bfe4ff6d1558acab7e015640790c26411818bdbe17eca",
            65538: "c2bcd50bb7835037cf5b22f9c19d277982d4501114e82a756752e24f87a63890",
            65539: "d90d62e6b738b6e9066d0f8605e0e688b3f1a8daf1631a6dd09f89821cc21574",
            66560: "ac803d7940a0bb6c8c8c2bd5235da72b3aa79af0738707c1fa7230714bdc9579",
            131072: "306baba93b1a393cbd35172837c98b0f59a41f64e1b2682ae102d8b2534b9e1c",
            131073: "f837d4254d24ba3d50fe3743d46e4af6db5f5d6ab0469197d94e7ba1e906c4d8",
        }
        for n, digest in vectors.items():
            with self.subTest(size=n):
                data = bytes(i % 251 for i in range(n))
                self.assertEqual(
                    self.invoke("--blake3", data=data), f"{digest}  -\n".encode()
                )
        self.assertEqual(self.invoke(), f"{vectors[0]}  -\n".encode())

    def test_paths_and_stdin(self):
        with TemporaryDirectory() as root:
            Path(root, "a b").write_bytes(b"abc")
            Path(root, "-").write_bytes(b"literal")
            actual = self.invoke(
                "a b", "--sha256", "-", "-", "--", "-", cwd=root, data=b"x"
            )
            expected = sha_line(b"abc", "a b") + sha_line(b"x") + sha_line(b"")
            self.assertEqual(actual, expected + sha_line(b"literal", "./-"))

    def test_long_batch(self):
        with TemporaryDirectory() as root:
            Path(root, "x").write_bytes(b"y")
            actual = self.invoke("--sha256", *(["x"] * 1000), cwd=root)
            self.assertEqual(actual, sha_line(b"y", "x") * 1000)

    def test_errors_preserve_other_files(self):
        with TemporaryDirectory() as root:
            Path(root, "ok").write_bytes(b"ok")
            for bad in ("missing", "."):
                with self.subTest(path=bad):
                    actual = self.invoke(
                        "--sha256", "ok", bad, "ok", cwd=root, status=2
                    )
                    self.assertEqual(actual, sha_line(b"ok", "ok") * 2)

    def test_options(self):
        self.assertIn(b"--sha256", self.invoke("--help"))
        for args in (
            ("-a", "sha256"),
            ("--algorithm=sha256",),
            ("--algorithm", "sha256"),
        ):
            self.assertEqual(self.invoke(*args), sha_line(b""))
        tagged = f"SHA256 (-) = {hashlib.sha256(b'abc').hexdigest()}\n".encode()
        self.assertEqual(self.invoke("--sha256", "--tag", data=b"abc"), tagged)
        for args in (
            ("-a",),
            ("--unknown",),
            ("--algorithm", "unknown"),
            ("-", "--bad"),
        ):
            self.assertEqual(self.invoke(*args, status=2), b"")


if __name__ == "__main__":
    unittest.main()
