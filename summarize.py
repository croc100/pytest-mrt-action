"""Parse mrt check --format json output and write a GitHub job summary (markdown)."""

import json
import sys


def main() -> None:
    raw = sys.argv[1] if len(sys.argv) > 1 else sys.stdin.read()

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        print("## Migration safety check\n\n```\n" + raw + "\n```")
        return

    summary = data.get("summary", {})
    errors = summary.get("errors", 0)
    warnings = summary.get("warnings", 0)
    checked = summary.get("checked", 0)
    skipped = summary.get("skipped", 0)
    version = data.get("version", "")

    if errors == 0 and warnings == 0:
        status = "passed"
        icon = ":white_check_mark:"
    elif errors > 0:
        status = "failed"
        icon = ":x:"
    else:
        status = "warnings"
        icon = ":warning:"

    lines = [
        f"## {icon} Migration safety check — {status}",
        "",
        f"pytest-mrt {version} &nbsp;·&nbsp; "
        f"{checked} checked &nbsp;·&nbsp; "
        f"{skipped} skipped &nbsp;·&nbsp; "
        f"**{errors} error(s)** &nbsp;·&nbsp; "
        f"**{warnings} warning(s)**",
        "",
    ]

    findings = data.get("findings", [])
    errors_list = [f for f in findings if f.get("severity") == "error"]
    warnings_list = [f for f in findings if f.get("severity") == "warning"]

    if errors_list:
        lines += ["### Errors", ""]
        lines += ["| Revision | Pattern | Message | Fixable |", "|---|---|---|---|"]
        for f in errors_list:
            fixable = ":hammer:" if f.get("fixable") else ""
            lines.append(
                f"| `{f.get('revision', '')}` "
                f"| `{f.get('pattern', '')}` "
                f"| {f.get('message', '')} "
                f"| {fixable} |"
            )
        lines.append("")

    if warnings_list:
        lines += ["### Warnings", ""]
        lines += ["| Revision | Pattern | Message | Fixable |", "|---|---|---|---|"]
        for f in warnings_list:
            fixable = ":hammer:" if f.get("fixable") else ""
            lines.append(
                f"| `{f.get('revision', '')}` "
                f"| `{f.get('pattern', '')}` "
                f"| {f.get('message', '')} "
                f"| {fixable} |"
            )
        lines.append("")

    if not findings:
        lines.append("No issues found.")

    print("\n".join(lines))


if __name__ == "__main__":
    main()
