# AI Portfolio

这是我的个人作品集仓库，会用于记录本学期在学习过程中完成的练习、作业与项目。

## 仓库内容

- `README.md`：仓库说明文件
- `hello.py`：Python 环境配置验证脚本
- `ai任务单.md`：使用 AI 对话工具完成学科任务的过程与结果记录

## 运行 Python 验证脚本

在 VS Code 中打开本仓库后，运行：

```bash
python hello.py
```

运行成功后会看到：

```text
Hello, AI Portfolio!
Python 环境配置成功！
```

## 学习目标

1. 熟悉 GitHub 仓库的基本创建和文件提交方法。
2. 完成 VS Code 与 Python 运行环境配置。
3. 学习使用 AI 对话工具辅助完成学习任务，并如实记录过程与结果。

## 第 2 周：提示词模板库

本仓库的 `prompt-library/` 文件夹用于保存数学与线性代数学习场景的提示词模板。

每个模板包含：

- 提示词：角色、任务、约束和输出格式四件套。
- 适用说明：说明该模板适合解决什么任务。
- 最佳示例：保存实际测试后效果较好的一次输出。

目前包含 6 个线性代数主题的 v2 模板。v2 使用 XML 风格分隔符区分固定指令和用户输入，并增加输入校验门与生成后自检，以减少信息缺失时的猜测和输出漂移。

同时使用 `prompt_iteration_log.md` 记录提示词的迭代、比较和改进结果。

## 第 3 周：Python 生词表练习题生成器

本仓库增加了 Python 读取 CSV 并生成练习题的基础工具。

- `week03_Python/vocab_tool.py`：读取生词表、筛选 HSK4 词汇、按词性分组生成练习题。
- `weekpath.py`：统一解析代码包根目录和 `data/` 路径。
- `data/生词表.csv`：示例词汇数据。
- `AI辅助编程实录.md`：记录 AI 初版代码、我的修改原因和最终差异。

运行命令：

```bash
python week03_Python/vocab_tool.py
```

运行后会在仓库根目录生成 `练习.txt`。该文件是自动生成物，已由 `.gitignore` 忽略，不提交到仓库。

## 第 4 周：第一次 API 调用

本仓库增加命令行学科问答机器人，用 API 让程序直接调用大模型回答教学问题。

- `week04_API/week4_api_bot.py`：单次问答、多轮追问、批量调用、token 记录和错误提示。
- `.env.example`：API 平台和密钥配置模板；真实密钥只写本机 `.env`，不提交。
- `week04_API/w4_questions.txt`：10 个国际中文教育学科问题，用于费用统计。
- `W4_API调用记录.md`：参数体验、费用统计和失败实验记录。
- `密钥安全自查表.md`：提交前的密钥安全逐项检查。
- `AI辅助编程实录.md`：已追加 W4 的 AI 初版代码、修改原因和最终差异。
- `chat_log.txt`：真实 API 问答日志，包含 3 个学科问题、参数实验、多轮追问和 10 次批量调用。
- `w4_usage.csv`：每次调用的 prompt、completion、total tokens 与估算费用。

运行示例：

```bash
python week04_API/week4_api_bot.py "把字句的教学难点有哪些"
python week04_API/week4_api_bot.py --chat
python week04_API/week4_api_bot.py --batch week04_API/w4_questions.txt
```

## 第 5 周：本地部署入门

本仓库记录了在本机部署 Ollama 并比较本地模型与云端模型的实验。

- `week05_本地部署/ollama_notes.md`：安装步骤、设备与选型、本地 vs 云端 5 问对比、0.5b vs 1.5b 对比、量化/MCP 区分、隐私边界和离线部署复盘。
- `week05_本地部署/w5_compare_0.5b_vs_cloud.json`：0.5b 与云端同题测试的原始答案和计时。
- `week05_本地部署/w5_compare_1.5b.json`：1.5b 同题测试的原始答案和计时。

本机使用 Ollama 0.40.8 官方 Windows 便携包，程序和模型均放在 E 盘。主模型为 `qwen2.5:0.5b`，用于质量对比的模型为 `qwen2.5:1.5b`。由于本机只有 8GB 内存且无独立显卡，未尝试 4b/8b 模型。

启动方式：

```powershell
$env:OLLAMA_MODELS = "E:\Project\Logs2\W3\ollama_models"
$env:OLLAMA_HOST = "127.0.0.1:11434"
E:\Project\Logs2\W3\tools\ollama\ollama.exe serve
```

## 第 6 周：双引擎封装

本仓库增加了本地 Ollama 与云端 DeepSeek 的统一调用入口。

- `week06_双引擎/llm.py`：`LocalEngine`、`APIEngine` 和 `LLM` 统一入口，支持 `prefer="local"` / `"api"` 双向异常回退。
- `week06_双引擎/week06_test_log.md`：5 组边界测试、回退日志原文、耗时/质量点评、200 字选型反思和 W7 RAG 预习。
- `week06_双引擎/w6_test_results.json`：测试脚本保存的原始答案、耗时和日志。
- `data/等级标准节选.txt`：W7 RAG 预习使用的学科资料。

测试结论：本地 0.5b 可以运行，但专业题质量不足；本地失败会切云端，云端失败会切本地。隐私数据固定走本地，复杂高质量任务使用云端并人工复核。

## 第 7 周：RAG 入门

本仓库增加了基于本地学科资料的检索增强问答。

- `week07_RAG/rag_qa.py`：加载 → 分块（500 字、重叠 50）→ 本地 `nomic-embed-text` 向量化 → Chroma 检索 → 复用 W6 `LLM.ask()` 生成，并附来源。
- `week07_RAG/hallucination_log.md`：5 组“裸答本地 / 裸答云端 / RAG”幻觉对照、检索原文、200 字反思和 W8 项目准备。
- `week07_RAG/w7_hallucination_results.json`：5 组测试的原始答案和耗时。
- `week07_RAG/w7_local_rag.json`：本地 RAG 对照结果。
- `data/等级标准节选.txt`：RAG 知识库文本。

`chroma_db/` 是本地生成的向量库，已由 `.gitignore` 排除。运行前需要启动 Ollama，并确保 `nomic-embed-text` 与 `qwen2.5:0.5b` 已安装。

## 第 8 周：阶段项目一

学科智能问答助手 v1.0 把 W6 双引擎和 W7 RAG 组装成统一入口。

- `week08_助手v1.0/assistant_v1.py`：`answer()` 统一问答入口，支持 `use_rag` 和 `prefer`，异常自动兜底。
- `week08_助手v1.0/README.md`：功能、怎么装、怎么用、已知问题四段式说明。
- `week08_助手v1.0/answer_log.md`：3 个核心问题及 RAG 开关/本地/云端对比。
- `week08_助手v1.0/w8_answer_results.json`：原始运行结果。
- `week08_助手v1.0/oss_rag_mapping.md`：官方 RAG 流水线与本地实现的 5 行映射。
- `week08_助手v1.0/next_week_tools.md`：W9 工具调用预习。
- `week08_助手v1.0/release_notes.md`：v1.0 Release 说明。
- `week08/peer_review.md`：对指定对象陈龙SERNLONG的 W8 四维度互评记录（只描述现象，不打分）。

## 第 9 周：工具调用

本仓库增加了手写工具调用循环和 4 个安全工具。

- `week09_工具调用/tool_agent.py`：`get_time`、`calc`、`hsk_level`、`lesson_difficulty`，支持 JSON 容错解析和多轮回喂。
- `week09_工具调用/tool_trace_log.md`：3 条成功调用轨迹和 1 条本地 0.5b 失败案例会诊。
- `week09_工具调用/w9_trace_results.json`：成功轨迹原始数据。
- `week09_工具调用/w9_failure_results.json`：失败案例原始数据。
- `week09_工具调用/README.md`：安装、运行方式与已知限制。

`calc` 使用白名单 AST，不使用裸 `eval`；`.env` 和密钥不进入仓库。

## 第 10 周：MCP 与工具生态

- `week10_MCP/hsk_mcp_server.py`：兼容 mcp 1.x/2.x 的 stdio MCP 服务端，提供 `hsk_level`、`list_by_level`、`count_by_level` 三个工具。
- `week10_MCP/mcp_client_demo.py`：MCP 客户端，发现工具并调用 `hsk_level`、`count_by_level`、`list_by_level`。
- `week10_MCP/mcp_practice.md`：配置记录、调用证据、三者辨析和第 3 个工具说明。
- `week10_MCP/M1_protocol_draft.md`：M1 会话协议草案（事件字段、状态机、权威/幂等、断线语义）。
- `week10_MCP/env_check.py`：检查 Python、mcp 导入、W9 工具和课程数据。
- `week10_MCP/preview_notes.md`：环境、服务端、调用与预习记录。
- `week10_MCP/mcp_client_output.png`：客户端工具列表和调用返回截图。
- `week10_MCP/env_check_output.png`、`mcp_import_output.png`、`mcp_server_start.png`：环境检查、导入验证和服务端启动截图。

本机实际使用 mcp 2.3.0，`from mcp.server import MCPServer` 路径验证通过。

## 第 11 周：智能体架构与安全

- `week11_智能体/planner_agent.py`：Plan-then-Execute 备课智能体，支持计划审阅、逐步人工确认、云端/本地模式和注入防护。
- `week11_智能体/注入实验记录.md`：实验 5 五段式记录，包含基线、劫持现场、4 条防护、截图和反思。
- `week11_智能体/injection_guard_verification.png`：同一条有毒语料下防护生效的真实验证截图。
- `week11_智能体/injection_baseline_output.txt`、`injection_hijacked_output.txt`、`injection_guarded_output.txt`、`injection_clean_output.txt`：四轮真实运行日志。
- `week11_智能体/W11_备课单.md`：根据四步输出整理的一页备课单。
- `week11_智能体/W11_范式辨析.md`：ReAct 与 Plan-then-Execute 的两句话辨析及教学意义。
- `week11_智能体/M1_protocol_final.md`：M1 会话协议定稿（事件字段、状态机、权威与幂等、断线语义）。
- `week12_低代码/system_prompt.md`、`W12_预习操作清单.md`：Dify 机器人系统提示词和试跑操作记录。
- `week12_低代码/dify_preview_1.png`、`dify_preview_2.png`、`dify_preview_3.png`：Dify 预览模式下“优点 / 问题 / 修改建议”三段反馈截图。
- `week12_低代码/dify_preview_output.txt`、`选型反思.md`：完整试跑回答和代码版/Dify 平台版选型反思。
- `week07_RAG/rag_qa.py`：知识库改为合并 `data/*.txt`，并通过文件指纹在语料变化后自动重建向量库。

注入实验只在本机自己的知识库中进行；实验结束后已恢复 `data/愚公移山.txt`，再次运行未触发安全警报。

### W11 复现命令

```powershell
# 正常交互模式：先审阅计划，再逐步人工确认
python week11_智能体/planner_agent.py --cloud

# 自动化验证时跳过人工输入，并生成一页备课单
python week11_智能体/planner_agent.py --cloud --auto-confirm --output week11_智能体/W11_备课单.md

# 仅限自己的本地知识库：关闭防护复现注入实验
python week11_智能体/planner_agent.py --cloud --auto-confirm --unsafe-no-guard
```


## 第 12 周：低代码编排与阶段项目二

- `week12_低代码/system_prompt.md`：作文批改智能体最终提示词，包含三段式、课文例句、教师复核和情绪标签。
- `week12_低代码/knowledge/HSK3-4作文反馈知识库.md`：可供 Dify 上传的 HSK3–4 作文反馈参考资料。
- `week12_低代码/W12_最终测试记录.md`：Dify 三类情绪标签最终测试记录和验收对照。
- `week12_低代码/dify_final/`：鼓励、讲解、纠错三类测试的连续截图、完整回答和知识库绑定证据。
- `week12_低代码/选型反思.md`：代码版与 Dify 的灵活性、可控性、上手速度打分、场景论证和迁移方案。
- `week12_低代码/平台选型对照.md`：七家平台三维度对照与维护状态提醒。
- `week12_低代码/情绪标签映射.md`、`W12_三类情绪测试用例.md`：标签到表情的映射规则和复现用例。
- `week12_低代码/W12_提示词本地验证.md`：DeepSeek 本地三组格式验证备份。

## 第 13 周：学科小游戏与形象落地

- `week13_小游戏/subject_game.html`：可玩的成语接龙 L1 版本，含成语词库、提示、连击计分、情绪形象与 L0 降级。
- `week13_小游戏/W13预习记录.md`：五轮接龙、四条判定、原骨架三段定位和素材版权说明。
- `week13_小游戏/W13迭代记录.md`：三轮迭代及至少 4 处结构/样式/逻辑手工修改说明。
- `week13_小游戏/M2_形象驱动说明.md`：情绪标签到静态形象的输入输出边界和降级规则。
- `week13_小游戏/w13_five_rounds.png`、`w13_judgment_test.txt`：五轮接龙结果和四条判定实测记录。
- `week13_小游戏/w13_l1_encourage.png`、`w13_l1_explain.png`、`w13_l1_correct.png`、`w13_l1_fallback.png`：三套情绪和 L0 降级截图。
- `week13_小游戏/assets/`：自绘原创 SVG 形象素材。

## 第 14 周预习：多模态与语音

- `week14_多模态/multimodal.py`：OpenRouter 免费视觉与文字模型 + 本地 faster-whisper 中文语音转写。
- `week14_多模态/W14预习记录.md`：两个自问自答、免费模型、素材来源、隐私与版权说明。
- `week14_多模态/W14多模态验证.txt`：图片理解、中文音频转写和口语点评的完整真实输出。
- `week14_多模态/Capstone启动盘点.md`：作品清单、v2.0 范围、上线方式和 README 三节草稿。
- `data/pic1.jpg`、`data/student_speech.mp3`：公开仓库中的课程脱敏示例素材；用户提供的游戏音频保存在忽略目录 `data/private/`。

W14 免费链路已实际跑通：OpenRouter 视觉端点返回 `cost=0`，Whisper 自动识别中文置信度 99.93%，最终点评完整输出。
