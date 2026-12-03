"""Check Docker Compose services and save their states as JSON."""
import json
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SERVICES = ("db", "airflow", "rustfs", "grafana")


def run_docker(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["docker", "compose", *args], cwd=ROOT,
        capture_output=True, text=True, check=True,
    )


def inspect_container(container_id: str) -> dict[str, Any]:
    result = subprocess.run(
        ["docker", "inspect", container_id, "--format", "{{json .State}}"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    state = json.loads(result.stdout)
    health = state.get("Health") or {}
    return {
        "status": state.get("Status", "unknown"),
        "health": health.get("Status", "not_configured"),
    }


def get_container_state(service: str) -> dict[str, Any]:
    result = run_docker("ps", "-a", "-q", service)
    container_ids = result.stdout.split()
    if not container_ids:
        return {"service": service, "status": "not_created", "health": "unknown"}
    try:
        return {"service": service, **inspect_container(container_ids[0])}
    except (subprocess.CalledProcessError, json.JSONDecodeError) as error:
        return {
            "service": service, "status": "error", "health": "unknown",
            "details": str(error),
        }


def main() -> None:
    results = []
    for service in SERVICES:
        try:
            results.append(get_container_state(service))
        except (subprocess.CalledProcessError, FileNotFoundError) as error:
            results.append({
                "service": service, "status": "error", "health": "unknown",
                "details": str(error),
            })

    running_count = sum(item["status"] == "running" for item in results)
    report = {
        "checked_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "running_count": running_count,
        "services_total": len(SERVICES),
        "services": results,
    }
    output_file = ROOT / "monitoring" / "reports" / "service_status.json"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    for item in results:
        print(f"{item['service']} | {item['status']} | {item['health']}")
    print(f"Работающих сервисов: {running_count} из {len(SERVICES)}")
    print("Отчет сохранен:", output_file.relative_to(ROOT))


if __name__ == "__main__":
    main()
