# HL Input Master 語音下載

HL Input Master（HL 全能輸入助手）內建語音輸入要下載的檔案都放在這裡的 Release「voice-v1」：

- 官方 Handy 安裝檔（MIT，原封不動，來源 https://github.com/cjpais/Handy）
- 語音模型：TEA-ASR-1.1-mini（MIT，基礎模型 Qwen3-ASR 為 Apache-2.0）轉成的 GGUF；SenseVoice、Qwen3-ASR 0.6B 的官方 GGUF 副本
- 標點模型包：CT-Transformer（FunASR 模型授權）＋ sherpa-onnx（Apache-2.0）＋ onnxruntime（MIT）

一般使用者不用來這裡下載：HL Input Master 設定語音時會自動抓。公司網路擋下載時，可以在家裡下載 Release 裡的離線語音包 `HL-voice-pack-v1-TEA-ASR-1.1-mini-Q5_K_M.zip`（約 730 MB），帶到公司後在「語音」頁按「從檔案安裝離線語音包…」選它（不用解壓縮）。

`voice-catalog.json` 是程式讀的下載清單（自動產生）；要加新模型，改 `catalog-src.json` 推上 main 就好。

Release「ai-v1」是內建 AI 引擎：官方 Ollama（MIT）的 Windows 版，拿掉只有 NVIDIA CUDA 用得到的檔案，其他原封不動（做法見 `ai-engine/build_slim.py`）。一樣由程式自動下載，不用手動抓。
