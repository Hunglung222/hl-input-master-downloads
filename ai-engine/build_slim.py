"""把 Ollama 官方的 ollama-windows-amd64.zip 做成精簡版：拿掉 NVIDIA CUDA 檔案（約 1.7 GB），其他原封不動。

NVIDIA 顯示卡會改用 Vulkan（官方 zip 本來就有）。壓縮過的內容直接照抄、不重新壓縮，
所以同一份官方檔案每次做出來都一模一樣，HL Input Master 才能用固定的 SHA-256 檢查。

用法：python3 build_slim.py 官方.zip 輸出.zip
"""
import hashlib
import struct
import sys
import zipfile
from pathlib import Path

# 官方 v0.40.26 的檔案（https://github.com/ollama/ollama/releases/tag/v0.40.26）
OFFICIAL_SHA256 = "29af00634c3e9122d0c48bc4973b96b5a1fd62ce359b0a25043c36c522bfc891"
SKIP = ("lib/ollama/cuda_", "lib/ollama/rocm", "lib/ollama/mlx")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


def main(src, dst):
    got = sha256(src)
    if got != OFFICIAL_SHA256:
        sys.exit(f"官方檔案的檢查碼不符：{got}")
    license_text = (Path(__file__).parent / "OLLAMA_LICENSE").read_bytes()
    directory, count = b"", 0
    with open(src, "rb") as f, zipfile.ZipFile(src) as z, open(dst, "wb") as out:
        for i in z.infolist():
            if i.is_dir() or i.filename.startswith(SKIP):
                continue
            f.seek(i.header_offset)
            head = f.read(30)
            skip = sum(struct.unpack("<HH", head[26:30]))
            f.seek(i.header_offset + 30 + skip)
            data = f.read(i.compress_size)
            count, directory = add(out, directory, count, i.filename, i.compress_type, i.CRC, data, i.file_size)
        count, directory = add(out, directory, count, "OLLAMA_LICENSE", 0, zipfile.crc32(license_text), license_text, len(license_text))
        start = out.tell()
        out.write(directory)
        out.write(struct.pack("<4s4H2LH", b"PK\5\6", 0, 0, count, count, len(directory), start, 0))
    with zipfile.ZipFile(dst) as z:
        if bad := z.testzip():
            sys.exit(f"壞掉的檔案：{bad}")
        names = z.namelist()
    for must in ("ollama.exe", "lib/ollama/llama-server.exe", "lib/ollama/vulkan/ggml-vulkan.dll", "lib/ollama/LLAMA_CPP_LICENSE"):
        assert must in names, must
    print(Path(dst).name, Path(dst).stat().st_size, sha256(dst))


def add(out, directory, count, name, method, crc, data, size):
    name, at = name.encode(), out.tell()
    common = struct.pack("<5H3L2H", 20, 0, method, 0, 33, crc, len(data), size, len(name), 0)
    out.write(b"PK\3\4" + common + name + data)
    directory += b"PK\1\2" + struct.pack("<H", 20) + common + struct.pack("<3H2L", 0, 0, 0, 0, at) + name
    return count + 1, directory


if __name__ == "__main__":
    main(*sys.argv[1:3])
