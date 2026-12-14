# W14 多模态接入：图像理解 + 语音转写
# 依赖：openai requests python-dotenv（复用 W4/W6）
# 本机适配：优先 QWEN_API_KEY；没有时自动使用 DASHSCOPE_API_KEY。
import base64
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import weekpath  # noqa: E402

weekpath.load_env()

import openai  # noqa: E402

_client = None


def _key_and_base_url():
    """返回当前可用的密钥、Base URL 和通道名称。"""
    qwen_key = (os.getenv("QWEN_API_KEY") or "").strip()
    if qwen_key and "your_" not in qwen_key:
        return (
            qwen_key,
            os.getenv("QWEN_BASE_URL", "https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1"),
            "QWEN_API_KEY",
        )

    dashscope_key = (os.getenv("DASHSCOPE_API_KEY") or "").strip()
    if dashscope_key and "your_" not in dashscope_key:
        return (
            dashscope_key,
            os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
            "DASHSCOPE_API_KEY",
        )

    raise RuntimeError(
        "未配置多模态密钥：请在 .env 中填写 QWEN_API_KEY 或 DASHSCOPE_API_KEY。"
        "不要把真实密钥提交到仓库。"
    )


def get_client():
    """按需创建 OpenAI 兼容客户端，缺密钥时给出可操作的报错。"""
    global _client
    if _client is None:
        key, base_url, _ = _key_and_base_url()
        _client = openai.OpenAI(base_url=base_url, api_key=key)
    return _client


def image_to_exercise(image_path):
    """看图生成“看图写话”练习题和 3 条评分要点。"""
    with open(image_path, "rb") as handle:
        image_data = base64.b64encode(handle.read()).decode()
    ext = os.path.splitext(image_path)[1].lstrip(".").lower() or "jpeg"
    mime = "image/png" if ext == "png" else "image/jpeg"
    model = (
        os.getenv("QWEN_MODEL_VISION")
        or os.getenv("DASHSCOPE_VISION_MODEL")
        or "qwen-vl-plus"
    )
    response = get_client().chat.completions.create(
        model=model,
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": "基于这张图出一道国际中文“看图写话”练习题，并附 3 条评分要点。"},
                {"type": "image_url", "image_url": {"url": "data:%s;base64,%s" % (mime, image_data)}},
            ],
        }],
        max_tokens=500,
    )
    return response.choices[0].message.content


def speech_to_text(audio_path):
    """通过 OpenAI 兼容音频转写接口获取文字，失败时抛出可读错误。"""
    model = (
        os.getenv("QWEN_MODEL_ASR")
        or os.getenv("DASHSCOPE_ASR_MODEL")
        or "qwen3-asr-flash"
    )
    with open(audio_path, "rb") as handle:
        response = get_client().audio.transcriptions.create(model=model, file=handle)
    return getattr(response, "text", "") or str(response)


if __name__ == "__main__":
    _, _, provider = _key_and_base_url()
    print("【密钥通道】", provider, "已就绪（不显示密钥内容）")
    print("【OpenAI 版本】", openai.__version__)
    pic = weekpath.data_path("pic1.jpg")
    audio = weekpath.data_path("student_speech.mp3")

    if os.path.exists(pic):
        print("【看图写话】\n", image_to_exercise(pic))
    else:
        print("跳过图像：未找到 data/pic1.jpg（自行放入一张教学图片即可）")

    if os.path.exists(audio):
        try:
            text = speech_to_text(audio)
            print("【转写文本】\n", text)
            from llm import LLM

            print("【口语点评】\n", LLM().ask(
                "请按口语流利度框架点评这段转写文本：\n" + text,
                prefer="api",
                max_tokens=500,
            ))
        except Exception as exc:
            print("【语音转写失败】", type(exc).__name__, str(exc)[:300])
    else:
        print("跳过语音：未找到 data/student_speech.mp3")

# 隐私纪律：放入真实学生作文/录音/照片前必须脱敏并取得授权；
# data/private/ 已在 .gitignore 中排除，绝不提交进公开仓库。
