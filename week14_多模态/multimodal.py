# W14 多模态接入：图像理解 + 语音转写
# 免费优先：OpenRouter 免费多模态模型；同时保留 QWEN/DASHSCOPE 兼容通道。
# 依赖：openai requests python-dotenv
import base64
import mimetypes
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import weekpath  # noqa: E402

weekpath.load_env()

import openai  # noqa: E402
import requests  # noqa: E402

# faster-whisper 通过镜像下载模型，避免官方站点在当前网络不可达。
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL",
    "nvidia/nemotron-3.5-super-vl:free",
)
OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
_client = None
_local_audio_engine = None


def provider_info():
    """按优先级选择可用通道，返回通道名、Key、Base URL 和模型。"""
    openrouter_key = (os.getenv("OPENROUTER_API_KEY") or "").strip()
    if openrouter_key and "your_" not in openrouter_key:
        return "OpenRouter", openrouter_key, OPENROUTER_BASE_URL, OPENROUTER_MODEL

    qwen_key = (os.getenv("QWEN_API_KEY") or "").strip()
    if qwen_key and "your_" not in qwen_key:
        return (
            "QWEN_API_KEY",
            qwen_key,
            os.getenv("QWEN_BASE_URL", "https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1"),
            os.getenv("QWEN_MODEL_VISION", "qwen4-max"),
        )

    dashscope_key = (os.getenv("DASHSCOPE_API_KEY") or "").strip()
    if dashscope_key and "your_" not in dashscope_key:
        return (
            "DASHSCOPE_API_KEY",
            dashscope_key,
            os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
            os.getenv("DASHSCOPE_VISION_MODEL", "qwen-vl-plus"),
        )

    raise RuntimeError(
        "未配置多模态密钥：请在 .env 中填写 OPENROUTER_API_KEY、QWEN_API_KEY "
        "或 DASHSCOPE_API_KEY。真实密钥不要提交到仓库。"
    )


def get_client():
    """为 OpenAI 兼容通道按需创建客户端。"""
    global _client
    if _client is None:
        _, key, base_url, _ = provider_info()
        _client = openai.OpenAI(base_url=base_url, api_key=key)
    return _client


def image_to_data_url(image_path):
    """把本地图片转成 data URL，供多模态模型读取。"""
    with open(image_path, "rb") as handle:
        image_data = base64.b64encode(handle.read()).decode()
    mime_type = mimetypes.guess_type(image_path)[0] or "image/jpeg"
    return "data:%s;base64,%s" % (mime_type, image_data)


def image_to_exercise(image_path):
    """看图生成“看图写话”练习题和 3 条评分要点。"""
    provider, key, base_url, model = provider_info()
    data_url = image_to_data_url(image_path)
    prompt = "基于这张图出一道国际中文“看图写话”练习题，并附 3 条评分要点。"
    content = [
        {"type": "text", "text": prompt},
        {"type": "image_url", "image_url": {"url": data_url}},
    ]

    if provider == "OpenRouter":
        response = requests.post(
            base_url.rstrip("/") + "/chat/completions",
            headers={
                "Authorization": "Bearer " + key,
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/Tws-Z/ai-portfolio",
                "X-Title": "HSK Multimodal Preview",
            },
            json={
                "model": model,
                "messages": [{"role": "user", "content": content}],
                "max_tokens": 1200,
                "temperature": 0.2,
                "reasoning": {"enabled": False},
            },
            timeout=180,
        )
        response.raise_for_status()
        payload = response.json()
        return payload["choices"][0]["message"]["content"]

    response = get_client().chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": content}],
        max_tokens=600,
    )
    return response.choices[0].message.content


def extract_response_text(payload):
    """兼容 Responses API 的不同返回结构，提取文本。"""
    if payload.get("output_text"):
        return payload["output_text"]
    texts = []
    for item in payload.get("output", []):
        for content in item.get("content", []):
            text = content.get("text")
            if text:
                texts.append(text)
    return "\n".join(texts).strip() or str(payload)




def speech_to_text_local(audio_path):
    """使用 faster-whisper 在本地免费转写，模型缓存在 E 盘且不入仓。"""
    global _local_audio_engine
    if _local_audio_engine is None:
        from faster_whisper import WhisperModel

        model_size = os.getenv("WHISPER_MODEL", "base")
        cache_dir = os.getenv("WHISPER_CACHE", weekpath.root_path("models", "whisper"))
        os.makedirs(cache_dir, exist_ok=True)
        _local_audio_engine = WhisperModel(
            model_size,
            device="cpu",
            compute_type="int8",
            download_root=cache_dir,
        )
    segments, _ = _local_audio_engine.transcribe(
        audio_path,
        language="zh",
        vad_filter=True,
        beam_size=5,
    )
    return "".join(segment.text for segment in segments).strip()

def speech_to_text(audio_path):
    """把 MP3/WAV 转成文字。OpenRouter 模式使用本地 faster-whisper 免费转写。"""
    provider, key, base_url, model = provider_info()
    ext = os.path.splitext(audio_path)[1].lstrip(".").lower() or "mp3"
    audio_format = "wav" if ext == "wav" else "mp3"

    if provider == "OpenRouter":
        return speech_to_text_local(audio_path)

    with open(audio_path, "rb") as handle:
        response = get_client().audio.transcriptions.create(model="qwen3-asr-flash", file=handle)
    return getattr(response, "text", "") or str(response)




def text_feedback(text):
    """优先使用同一把 OpenRouter Key 做文字点评；其他通道回退 W6 DeepSeek。"""
    provider, key, base_url, model = provider_info()
    if provider == "OpenRouter":
        response = requests.post(
            base_url.rstrip("/") + "/chat/completions",
            headers={
                "Authorization": "Bearer " + key,
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/Tws-Z/ai-portfolio",
                "X-Title": "HSK Multimodal Preview",
            },
            json={
                "model": model,
                "messages": [{
                    "role": "user",
                    "content": "请用简洁中文按‘优点 / 问题 / 修改建议’三段点评这段口语转写，每段 2 条，并指出可能的转写误识别。\n" + text,
                }],
                "max_tokens": 700,
                "temperature": 0.2,
                "reasoning": {"enabled": False},
            },
            timeout=180,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]

    from llm import LLM

    return LLM().ask(
        "请用简洁中文按‘优点 / 问题 / 修改建议’三段点评这段口语转写，每段 2 条，并指出可能的转写误识别。\n" + text,
        prefer="api",
        max_tokens=500,
    )


if __name__ == "__main__":
    provider, _, _, model = provider_info()
    print("【多模态通道】", provider)
    print("【模型】", model)
    print("【OpenAI 版本】", openai.__version__)

    pic = weekpath.data_path("pic1.jpg")
    public_audio = weekpath.data_path("student_speech.mp3")
    ai_audio = weekpath.data_path("private", "student_speech_ai.mp3")
    wiki_audio = weekpath.data_path("private", "student_speech_wiki.mp3")
    if os.path.exists(wiki_audio):
        audio = wiki_audio
    elif os.path.exists(ai_audio):
        audio = ai_audio
    else:
        audio = public_audio

    if os.path.exists(pic):
        print("【看图写话】\n", image_to_exercise(pic))
    else:
        print("跳过图像：未找到 data/pic1.jpg")

    if os.path.exists(audio):
        print("【音频】", audio)
        try:
            text = speech_to_text(audio)
            print("【转写文本】\n", text)
            print("【口语点评】\n", text_feedback(text))
        except Exception as exc:
            print("【语音转写失败】", type(exc).__name__, str(exc)[:300])
    else:
        print("跳过语音：未找到音频文件")

# 隐私纪律：真实学生录音/照片必须脱敏并取得授权；
# data/private/ 已被 .gitignore 排除，版权或隐私素材绝不提交。
