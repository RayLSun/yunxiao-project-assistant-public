[English](README.md) | 简体中文

# 云效项目助手

用于阿里云云效（Alibaba Cloud DevOps）项目协作的 Python 工具集：
查询需求、导出迭代与工时、通过 CLI 创建需求和任务。

## 功能

- 查询需求列表和需求详情
- 导出迭代数据到 Excel
- 按角色导出迭代任务
- 导出团队创建的需求
- 统计迭代工时
- 创建需求和任务

## 安装

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp config/yunxiao_config.example.json config/yunxiao_config.json
```

Windows PowerShell 可使用：

```powershell
Copy-Item config\yunxiao_config.example.json config\yunxiao_config.json
```

## 配置

编辑 `config/yunxiao_config.json`，至少填写以下字段：

- `yunxiao_token`：云效个人访问令牌
- `organization_id`：云效组织 ID
- `project_id`：云效项目 ID
- `requirement.types.*.workitem_type_id`：组织内需求类型 ID
- `team.members`：团队成员姓名和云效用户 ID

完整配置结构见 `config/yunxiao_config.example.json`。

## 使用

```bash
python scripts/list_requirements.py --format table
python scripts/get_requirement.py --serial <SERIAL>
python scripts/export_sprint.py --sprint-keyword "Sprint"
python scripts/export_sprint_workload.py --sprint-name "Sprint"
python scripts/create_requirement.py --title "需求标题" --description "需求描述" --dry-run
python scripts/create_tasks.py --sprint-name "Sprint" --dry-run
```

写操作请始终先运行 `--dry-run` 预览，再执行真实写入。

## 脚本说明

| 脚本 | 用途 |
|---|---|
| `create_requirement.py` | 创建需求 |
| `create_tasks.py` | 创建任务以补齐工时 |
| `export_sprint.py` | 导出迭代工作项到 Excel |
| `export_sprint_tasks_by_role.py` | 按角色导出迭代任务 |
| `export_sprint_workload.py` | 导出迭代工时统计 |
| `export_team_requirements.py` | 导出团队创建的需求 |
| `fetch_for_prd.py` | 获取需求数据用于生成 PRD |
| `get_requirement.py` | 按编号查询单个工作项 |
| `list_requirements.py` | 查询需求列表 |

## 安全

不要提交 `config/yunxiao_config.json`。令牌、组织 ID、项目 ID 和团队信息应只保存在本地配置中，不要写入代码、日志或命令历史。

## 贡献

参见 `CONTRIBUTING.md`。

## 许可证

MIT
