# Pytest + YAML 接口自动化测试框架

一个面向测试人员的轻量级 API 自动化框架，基于 **Python、Pytest、Requests、YAML、CSV、Logging 和 Allure**。接口地址、请求方法、请求参数、响应提取和断言规则均可写在 YAML 中，测试人员不需要为每个接口重复编写请求代码。

仓库地址：<https://github.com/Rora-lyt/pytest-yaml-api-automation-framework>

项目同时提供 Modbus 接口读写、变量批量写入、工程创建、图片上传和接口关联示例，适合作为接口自动化学习模板或小型项目的基础框架。

> 本仓库是公开发布的源码整理版。原始会议录屏、含截图的 Word 文档、Allure 第三方安装包、日志、测试报告、虚拟环境、真实账号和内部网络配置均未上传。

## 设计目标

- 降低接口自动化用例编写门槛
- 将接口数据与 Python 执行逻辑分离
- 支持接口间参数传递和响应字段复用
- 通过 CSV 批量执行不同测试数据
- 统一管理公共地址、项目标识和数据库配置
- 使用 Pytest 完成用例发现、执行、参数化和失败重试
- 使用 Allure 生成可视化测试报告

## 技术栈

- Python 3.9 或更高版本
- Pytest
- Requests
- PyYAML
- Allure Pytest
- CSV 数据驱动
- PyMySQL / pyodbc
- Logging

原始资料使用 Python 3.9.13、Pytest 7.1.2 和 Allure 2.18.1。仓库不包含 Allure 二进制安装包，请通过官方发行渠道安装兼容版本。

## 工作流程

```mermaid
flowchart LR
    A["YAML 接口用例"] --> D["Pytest 参数化执行"]
    B["CSV 测试数据"] --> D
    C["config.yml 公共配置"] --> E["动态参数替换"]
    D --> E
    E --> F["Requests 请求发送"]
    F --> G["响应字段提取"]
    G --> H["extract.yml 运行时变量"]
    G --> I["断言与日志"]
    I --> J["Allure 测试报告"]
```

## 项目结构

```text
.
├── common/
│   ├── requests_util.py       # 请求发送、动态替换、字段提取和断言
│   ├── parameters_util.py     # YAML 与 CSV 参数化
│   ├── yaml_util.py           # 配置和运行时变量读写
│   ├── mysql_util.py          # MySQL 查询封装
│   └── logger_util.py         # 日志封装
├── testcase/
│   ├── ModBus/                # Modbus 读写接口示例
│   └── test/                  # 工程、变量和文件上传示例
├── data/
│   ├── modbus/                # Modbus CSV 测试数据
│   ├── test/                  # 通用变量数据
│   └── picture/README.md      # 图片上传测试数据说明
├── config.example.yml         # 脱敏公共配置模板
├── extract.example.yml        # 运行时变量模板
├── debug_talk.py              # 自定义动态函数
├── conftest.py                # Pytest 会话初始化
├── pytest.ini                 # 用例发现和 Allure 配置
├── all_test.py                # 全量执行及报告生成入口
└── requirements.txt           # Python 依赖
```

## 快速开始

### 1. 创建虚拟环境

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 2. 创建本地配置

```powershell
Copy-Item config.example.yml config.yml
Copy-Item extract.example.yml extract.yml
```

编辑 `config.yml`，填写自己的测试环境：

- `base.cms_url`：业务接口基础地址
- `base.siot_url`：工业数据或 Modbus 接口基础地址
- `project.x_project`：可选项目标识
- `mysql`：可选数据库校验连接

不要提交真实 Token、密码、项目编号或内网地址，`config.yml` 和 `extract.yml` 已被 `.gitignore` 排除。

### 3. 执行测试

执行全部用例：

```powershell
pytest
```

运行指定模块：

```powershell
pytest testcase/ModBus
pytest testcase/test
```

并行执行及失败重试：

```powershell
pytest -n auto --reruns 2
```

执行测试并生成 Allure HTML 报告：

```powershell
python all_test.py
```

`all_test.py` 会读取 `pytest.ini`，将 Allure 原始结果写入 `temp/`，再生成 `reports/` HTML 报告。使用前需要安装 Allure Commandline 并加入系统 `PATH`。

## YAML 用例规范

一条基本用例包含：

- `name`：接口名称
- `base_url`：基础服务地址
- `request`：请求方法、路径、参数和请求头
- `extract`：可选的响应字段提取规则
- `validate`：断言规则

```yaml
- name: 查询项目详情
  base_url: ${get_base_url(cms_url)}
  request:
    method: get
    url: /api/v1/project/${get_extract_data(project_id)}
    headers:
      X-Project: ${get_config(project,x_project)}
      Authorization: ${get_extract_data(Authorization)}
  extract:
    project_name: name
  validate:
    - equals: {status_code: 200}
    - contains: name
```

## 请求参数类型

| 关键字 | 用途 | 常见场景 |
| --- | --- | --- |
| `params` | URL 查询参数 | GET 查询、分页和筛选 |
| `json` | JSON 请求体 | REST API 创建或修改数据 |
| `data` | 表单请求体 | `application/x-www-form-urlencoded` |
| `files` | 文件上传 | `multipart/form-data` |

## CSV 数据驱动

YAML 通过 `parameters` 声明 CSV 字段：

```yaml
parameters:
  name-tagname-tagvalue: data/modbus/modbus_write.csv
```

在请求中使用 `$csv{字段名}`：

```yaml
json:
  tagDatas:
    $csv{tagname}: $csv{tagvalue}
```

CSV 第一行为字段名，后续每行会生成一组测试参数。

## 动态函数

`debug_talk.py` 中的方法可以通过 `${函数名(参数)}` 调用：

```yaml
name: 测试工程${get_random_number(100,999)}
base_url: ${get_base_url(cms_url)}
Authorization: ${get_extract_data(Authorization)}
```

可以继续扩展时间戳、随机数据、签名、加密和业务数据生成函数。

## 接口关联

使用 `extract` 从响应中保存数据：

```yaml
extract:
  access_token: access_token
  project_id: content
  first_id: id.0
  picture_group: '"key":"(.*?)"'
```

支持的方式：

- JSON 字段提取
- 完整响应内容：`content`
- 列表索引：`id.0`
- 正则表达式：`"(.*?)"`

后续用例使用 `${get_extract_data(project_id)}` 读取运行时值。

## 断言

当前示例主要使用：

```yaml
validate:
  - equals: {status_code: 200}
  - contains: access_token
```

- `equals`：实际结果等于预期结果
- `contains`：响应 JSON 或文本包含指定字段

框架的 `requests_util.py` 中还可以继续扩展不等于、范围、类型、长度和数据库断言。

## Modbus 示例

`testcase/ModBus` 使用 CSV 测试多种数据类型的读写，包括：

- 有符号和无符号整数
- 32 位浮点数
- 布尔值
- 字符串
- 离散量

运行前需要将 `config.yml` 中的 `siot_url` 指向隔离测试环境，并确认 CSV 中的变量名称存在。

## 公开发布说明

原始资料约 165 MB，包含源码压缩包、第三方 Allure 安装包、Word 教程和会议录屏。公开仓库只保留必要源码和重写后的文档：

- Allure 安装包属于第三方软件，不在本仓库重新分发
- 会议录屏可能包含屏幕、人员或内部环境信息，因此未公开
- 原 Word 文档含截图和网络信息，内容已整理为本 README
- 日志、报告、虚拟环境和缓存均为可再生成内容，未上传
- 示例图片未公开，请自行提供安全的测试图片

## 注意事项

- 文件上传、变量写入和 Modbus 写入可能改变测试环境数据，请勿连接生产环境。
- 原始源码中的部分中文注释存在编码显示问题，但 Python 和 YAML 结构可正常解析。
- 当前项目主要用于学习和基础框架演示，真实项目应补充鉴权刷新、超时、重试策略、Schema 校验和持续集成。
- 项目没有指定开源许可证，本仓库未擅自添加许可证。
