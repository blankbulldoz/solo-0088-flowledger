# 流笺 · IPFIX 采集复核台

流笺帮网络遥测工程师核对离线采集中的 IPFIX 导出记录。浏览器可以逐个查看消息、模板生命周期、序号证据及字段；计量工作纸用相同证据给出观测字节、采样估值和出处。交接件可以在独立证据库内复算。

## 启动

需要 Python 3.11 或更高版本及标准库 SQLite。无需安装第三方包。执行 `python3 -m flowledger` 后访问 `http://127.0.0.1:8128`，点击「打开岬角示例」。服务监听回环地址，默认库为 `.flowledger/flowledger.sqlite3`。用 `--port 8129 --database /path/to/flowledger.sqlite3` 可另起工位。

样例由 `examples/make_capture.py` 生成，运行 `python3 examples/make_capture.py` 可输出录制格式。生产录制须先按 TCP 会话切分成完整 IPFIX 消息。每个条目带稳定的 `session` 和消息 `hex`，数组顺序是采集顺序。重连使用新会话标识。输入示例使用保留地址和合成数字。

## 样例复核

- 消息 4 的序号跨 32 位回绕并连续。消息 5 缺口为 2。消息 6 当场撤回模板并留下未解集合；消息 8 重新定义模板 300 为代次 2，带企业变长字段。会话 `cape-b` 不共享旧会话定义。
- 消息 9 先写入倍率 99，随后发生非法模板替换，整条拒绝。消息 10 仍使用消息 5 记录的倍率 20。消息 12 显式清除倍率。消息 13 解码 1 条不可计量的记录，该记录仍影响消息 14 的连续性判断。
- 全窗口含 10 条可计量流，758 实测字节，5 条可估，已知估值小计 6820 字节。完整估值未知。工作纸先按流起点选行，后按会话、观测域及入口分组。端点条件双向匹配，仅可提供一整对。
- 工作纸可下载 CSV 或封存。交接件可粘贴到另一工位的「接收交接件」，两处生成相同摘要；改动结果、口径或输入而无法复算会收到拒绝。

## 同源 HTTP 接口

- `POST /api/captures` 接收录制文本，`GET /api/captures` 查可用录制。`GET /api/captures/{key}` 获取回放消息、数据记录及流。`GET /api/captures/{key}/raw` 获取完整录制。
- `GET /api/captures/{key}/worksheet?from=1770000000000&to=1770000001200` 复算半开窗口。`session`、`domain`、`ingress` 可任选，`peer_a` 与 `peer_b` 须成对。用 `/detail.csv` 取同范围明细。
- `POST /api/captures/{key}/handoff` 接收工作纸查询 JSON。`GET /api/handoffs/{key}` 下载交接件。`POST /api/handoffs` 在当前库独立复算并接收。

## 本机验证

`python3 -m compileall -q flowledger examples` 检查构建。`python3 -m examples.verify_http all` 对临时工位执行有界生产操作。可将 `all` 换为 `intake`、`templates`、`continuity`、`message`、`sampling`、`window`、`peers`、`csv`、`seal` 或 `receive`。自动化测试套件延后。详细模型见 `PROJECT_SPEC.md`。
