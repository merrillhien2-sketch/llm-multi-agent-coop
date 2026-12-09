# MultiAgentCoop

把任务交给 Planner、Executor、Reviewer 三个角色按顺序处理，后一个 agent 拿前一个的输出当输入，Executor 还能查 RAG 文档和调工具。想把一个请求拆成几步、又想保留每步中间结果的人可以用它。

## 怎么跑

```
git clone https://github.com/merrillhien2-sketch/llm-multi-agent-coop.git
cd llm-multi-agent-coop
pip install --editable .
multiagent --task "占位任务" --status
```

`--status` 只打印 agent 名单、工具列表、记忆条数和 RAG 文档数，不会触发 LLM 调用，适合先确认装好了没有。真正跑管线用 `multiagent --task "..." --pipeline "Planner,Executor,Reviewer"`；`--memory-path mem.json` 把长期记忆落到文件，`--add-documents docs.txt` 按行读入文本建 RAG 索引。

三个 agent 的 `_call_llm()` 都走 `langchain.llms.OpenAI`，运行前要设置 `OPENAI_API_KEY`。默认系统的 `ToolManager` 是空的，想用工具得自己注册：

```python
from multiagent.orchestrator import create_multi_agent_system
from multiagent import CalculatorTool

system = create_multi_agent_system()
system.add_tool(CalculatorTool())
print(system.solve("计算 2 的 10 次方")["final_result"])
```

## 自检

在仓库根目录执行：

```
python -m pytest -q
python selfcheck.py
```

pytest 输出（Python 3.12.10，未安装 torch、transformers、faiss、langchain）：

```
.........                                                                [100%]
9 passed in 0.52s
```

selfcheck 输出：

```
PASS package import
PASS memory
PASS tools
Starting multi-agent pipeline for task: selfcheck task
Pipeline: Planner -> Executor -> Reviewer

Pipeline completed. Final result from Reviewer:
Reviewer:Executor:Planner:selfcheck task
PASS orchestration
4/4 checks passed
```

pytest 覆盖 4 条记忆用例、3 条工具用例、2 条编排用例；selfcheck 依次检查包导入、记忆、工具、编排，任一失败打印 FAIL 并以退出码 1 结束。

## 能做什么

- `Orchestrator.run_pipeline()` 按 `pipeline` 顺序逐个调 agent，把上一步结果赋给 `current_input`，结果按 agent 名存进字典并追加一条到 `task_history`。
- `MultiAgentSystem.solve()` 默认管线是 `["Planner", "Executor", "Reviewer"]`，返回 `task`、`pipeline`、`results`、`final_result` 四个键。
- `PlannerAgent._generate_plan()` 要求模型给出 `steps`、`estimated_time`、`dependencies` 三个字段。
- `ExecutorAgent.process()` 先取 `build_context()` 的前 3 篇文档，再把 `get_tool_descriptions()` 拼进提示词，识别到 `{"name": ..., "parameters": ...}` 就调 `execute_tool()`。
- `ReviewerAgent._review_output()` 要求模型返回 `score`、`feedback`、`suggestions`。
- `ToolAgent._parse_tool_call()` 截取输入里第一个 `{` 到最后一个 `}` 之间的内容，当作工具调用 JSON 解析。
- `tools.py` 提供 `CalculatorTool`、`SearchTool`、`FileTool`、`CodeExecutorTool`，`create_default_tool_manager()` 能一次注册这四个。
- `MemoryManager.promote_to_long_term()` 把短期记忆里匹配查询的条目复制进长期记忆，`get_summary()` 返回两边各自的条数。
- `RAGManager.add_documents()` 用 all-MiniLM-L6-v2 取 `last_hidden_state[:, 0, :]` 当向量，写进 `faiss.IndexFlatL2(384)`，`retrieve()` 返回文档内容、metadata 和 L2 距离。
- `get_system_status()` 汇总 agent 名单、工具名、记忆条数和 RAG 文档数。

## 实现

- `multiagent/agents.py`：`BaseAgent` 维护 `message_history`，四个子类分别负责工具调用、任务拆解、执行和结果审阅，每个类都配了 `create_*` 工厂函数。
- `multiagent/orchestrator.py`：`Orchestrator` 管 agent 注册和顺序执行，`MultiAgentSystem` 负责装配默认三个角色、工具、记忆和 RAG。
- `multiagent/tools.py`：`BaseTool` 定义 `name`、`description`、`execute`、`get_schema` 四个方法，`ToolManager` 负责注册、查找、执行和拼工具说明。
- `multiagent/memory.py`：`ShortTermMemory` 带 `max_size` 上限，`LongTermMemory` 读写 JSON 文件，`MemoryManager` 把两者合成一个检索入口。
- `multiagent/rag.py`：`RAGManager` 负责 embedding、faiss 索引、top_k 检索和索引落盘，原文另外写进同名的 `_meta.json`；`faiss`、`transformers`、`torch` 在方法里导入，`import multiagent` 不依赖这三个库。
- `multiagent/cli.py`：解析任务、管线、记忆路径、文档路径和 `--status` 五个参数。
- `multiagent/__init__.py`：导出 agent、`Orchestrator`、`MultiAgentSystem`、`create_multi_agent_system`、记忆类、四个工具类和 `RAGManager`。
- `tests/`：pytest 覆盖记忆、工具、编排，以及没有 langchain 时的 Planner 兜底。
- `selfcheck.py`：依次检查包导入、记忆、工具、编排，失败时退出码为 1。
- `examples/multi_agent_workflow.py`：塞三篇说明文档，跑一次默认管线并打印最终结果和系统状态。

## 已知限制

- `MultiAgentSystem.__init__` 里直接 `ToolManager()`，没有调用 `create_default_tool_manager()`，默认状态下 Executor 的工具列表为空，CLI 也没有注册工具的参数。
- 三个 agent 的 `_call_llm()` 写死 `langchain.llms.OpenAI`，只捕获 `ImportError`；langchain 已安装但缺 `OPENAI_API_KEY` 时，`OpenAI()` 初始化会直接抛错，兜底分支不执行。
- 兜底返回的是硬编码内容（固定三步计划、`score: 80`），和输入任务无关。
- `CalculatorTool.execute()` 对输入直接 `eval()`，`CodeExecutorTool.execute()` 用 `subprocess` 跑 `python -c`，两者都没有沙箱或白名单。
- `SearchTool.execute()` 抓 `google.com/search` 的网页，把响应文本前 500 个字符原样返回，没有提取标题或摘要。
- `MemoryManager.retrieve()` 是不区分大小写的子串匹配，长期记忆每 `add()` 一次就整份 JSON 重写。
- `RAGManager` 的 `IndexFlatL2(384)` 与 all-MiniLM-L6-v2 的维度绑定，改 `embedding_model` 参数会出现维度不匹配。
- `run_pipeline()` 用 agent 名当结果 key，管线里重复写同一个名字会让前一步结果被覆盖。
- `MultiAgentSystem.add_documents()` 才首次创建 `RAGManager`，那时会下载 embedding 模型。
