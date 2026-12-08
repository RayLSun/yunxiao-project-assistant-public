#!/usr/bin/env python3
"""
Create a requirement in Yunxiao Projex.

Usage:
    python scripts/create_requirement.py --title "需求标题" --description "需求描述" --dry-run
    python scripts/create_requirement.py --title "需求标题" --type 技术 --assignee "姓名"
    python scripts/create_requirement.py --show-types
    python scripts/create_requirement.py --show-assignees
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(REPO_DIR / "lib"))

from yunxiao_client import (
    DEFAULT_DOMAIN,
    YunxiaoClient,
    build_config_from_sources,
    load_config_file,
    load_team,
)

DEFAULT_CONFIG_PATH = REPO_DIR / "config" / "yunxiao_config.json"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create a requirement in Yunxiao Projex.")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG_PATH))
    parser.add_argument("--domain", help=f"Yunxiao domain. Default: {DEFAULT_DOMAIN}")
    parser.add_argument("--token", help="Yunxiao personal access token. Prefer YUNXIAO_TOKEN.")
    parser.add_argument("--organization-id", help="Yunxiao organizationId.")
    parser.add_argument("--project-id", help="Yunxiao projectId.")
    parser.add_argument("--title", help="Requirement title.")
    parser.add_argument("--description", default="", help="Requirement description.")
    parser.add_argument("--type", default="业务", help="Requirement type key from config. Default: 业务")
    parser.add_argument("--assignee", help="Assignee name. Must match team.members[].name.")
    parser.add_argument("--dry-run", action="store_true", help="Preview the creation without writing.")
    parser.add_argument("--show-types", action="store_true", help="List configured requirement types.")
    parser.add_argument("--show-assignees", action="store_true", help="List configured assignees.")
    return parser.parse_args()


def show_types(file_config: dict[str, Any]) -> None:
    types = file_config.get("requirement", {}).get("types", {})
    if not types:
        print("No requirement types configured.")
        return
    print("Requirement types:")
    for key, info in types.items():
        name = info.get("name", "")
        type_id = info.get("workitem_type_id", "")
        fields = info.get("custom_fields", {})
        print(f"  {key} | {name} | workitem_type_id={type_id} | custom_fields={json.dumps(fields, ensure_ascii=False)}")


def show_assignees(file_config: dict[str, Any]) -> None:
    members = load_team(file_config)
    if not members:
        print("No team members configured.")
        return
    print("Team members:")
    for member in members:
        name = member.get("name", "")
        role = member.get("role", "")
        yunxiao_id = member.get("yunxiao_id", "")
        print(f"  {name} ({role}) -> {yunxiao_id or '(empty)'}")


def resolve_type(file_config: dict[str, Any], type_key: str) -> dict[str, Any]:
    types = file_config.get("requirement", {}).get("types", {})
    info = types.get(type_key)
    if not info:
        available = ", ".join(types.keys()) or "(none configured)"
        raise ValueError(f"Unknown requirement type '{type_key}'. Available: {available}")
    if not info.get("workitem_type_id"):
        raise ValueError(f"Requirement type '{type_key}' has no workitem_type_id configured.")
    return info


def resolve_assignee(file_config: dict[str, Any], assignee_name: str) -> tuple[str, str]:
    members = load_team(file_config)
    if not assignee_name:
        for member in members:
            if not member.get("exempt") and member.get("yunxiao_id"):
                return str(member.get("name", "")), str(member.get("yunxiao_id", ""))
        raise ValueError("No assignee specified and no default non-exempt member with yunxiao_id found.")
    for member in members:
        if member.get("name") == assignee_name:
            yunxiao_id = str(member.get("yunxiao_id", ""))
            if not yunxiao_id:
                raise ValueError(f"Assignee '{assignee_name}' has no yunxiao_id configured.")
            return assignee_name, yunxiao_id
    raise ValueError(f"Assignee '{assignee_name}' not found in team config.")


def main() -> int:
    args = parse_args()
    file_config = load_config_file(Path(args.config))
    if args.show_types:
        show_types(file_config)
        return 0
    if args.show_assignees:
        show_assignees(file_config)
        return 0

    cli_args = {
        "domain": args.domain,
        "token": args.token,
        "organization_id": args.organization_id,
        "project_id": args.project_id,
    }
    config = build_config_from_sources(file_config, cli_args)
    if not args.title:
        print("ERROR: --title is required.", file=sys.stderr)
        return 1

    type_info = resolve_type(file_config, args.type)
    assignee_name, assignee_id = resolve_assignee(file_config, args.assignee or "")
    custom_fields = type_info.get("custom_fields", {})
    type_name = type_info.get("name", args.type)

    print(f"=== Create Requirement ({'DRY RUN' if args.dry_run else 'LIVE'}) ===", file=sys.stderr)
    print(f"  Title:       {args.title}", file=sys.stderr)
    print(f"  Type:        {type_name}", file=sys.stderr)
    print(f"  Assignee:    {assignee_name} ({assignee_id})", file=sys.stderr)
    print(f"  Description: {args.description[:100]}{'...' if len(args.description) > 100 else ''}", file=sys.stderr)
    print(f"  Fields:      {json.dumps(custom_fields, ensure_ascii=False)}", file=sys.stderr)

    if args.dry_run:
        print("\n--dry-run: no requirement created. Remove --dry-run to execute.", file=sys.stderr)
        print(json.dumps({
            "dry_run": True,
            "title": args.title,
            "type": type_name,
            "assignee": assignee_name,
        }, ensure_ascii=False))
        return 0

    client = YunxiaoClient(config)
    result = client.create_workitem(
        subject=args.title,
        assigned_to=assignee_id,
        parent_id="",
        space_id=config["project_id"],
        workitem_type_id=type_info["workitem_type_id"],
        description=args.description,
        custom_field_values=custom_fields,
    )
    new_id = str(result.get("id") or result.get("identifier") or "")
    if not new_id:
        print(f"ERROR: No ID returned from API. Response: {json.dumps(result, ensure_ascii=False)[:500]}", file=sys.stderr)
        return 1

    try:
        detail = client.fetch_workitem_detail(new_id)
        serial = str(detail.get("serialNumber") or "")
        subject = str(detail.get("subject") or args.title)
    except Exception as exc:
        print(f"  WARNING: Failed to fetch detail for serialNumber: {exc}", file=sys.stderr)
        serial = ""
        subject = args.title

    url = f"https://devops.aliyun.com/projex/project/{config['project_id']}/req/{new_id}"
    output = {
        "id": new_id,
        "serialNumber": serial,
        "subject": subject,
        "type": type_name,
        "assignee": assignee_name,
        "url": url,
    }
    print(json.dumps(output, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
