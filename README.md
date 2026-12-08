[English](README.md) | [简体中文](README.zh-CN.md)

# Yunxiao Project Assistant

Python toolkit for Alibaba Cloud DevOps (Yunxiao) project collaboration:
query requirements, export sprints and workload, and create work items from the CLI.

## Features

- List and fetch requirements
- Export a sprint to Excel
- Export sprint workload and tasks by role
- Export team-created requirements
- Create requirements and tasks

## Install

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp config/yunxiao_config.example.json config/yunxiao_config.json
```

## Configure

Edit `config/yunxiao_config.json` and fill in:

- `yunxiao_token`: Yunxiao personal access token
- `organization_id`: Yunxiao organization ID
- `project_id`: Yunxiao project ID
- `requirement.types.*.workitem_type_id`: organization-specific requirement type IDs
- `team.members`: team member names and Yunxiao user IDs

See `config/yunxiao_config.example.json` for the full schema.

## Usage

```bash
python scripts/list_requirements.py --format table
python scripts/get_requirement.py --serial <SERIAL>
python scripts/export_sprint.py --sprint-keyword "Sprint"
python scripts/export_sprint_workload.py --sprint-name "Sprint"
python scripts/create_requirement.py --title "需求标题" --description "需求描述" --dry-run
python scripts/create_tasks.py --sprint-name "Sprint" --dry-run
```

## Scripts

| Script | Purpose |
|---|---|
| `create_requirement.py` | Create a requirement |
| `create_tasks.py` | Create tasks to fill workload gaps |
| `export_sprint.py` | Export sprint items to Excel |
| `export_sprint_tasks_by_role.py` | Export sprint tasks by role |
| `export_sprint_workload.py` | Export sprint workload |
| `export_team_requirements.py` | Export team-created requirements |
| `fetch_for_prd.py` | Fetch requirement data for PRD generation |
| `get_requirement.py` | Fetch one work item by serial number |
| `list_requirements.py` | List requirements |

## Security

Never commit `config/yunxiao_config.json`. Keep tokens out of code, logs, and shell history.

## Contributing

See `CONTRIBUTING.md`.

## License

MIT
