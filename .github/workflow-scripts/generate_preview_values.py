#!/usr/bin/env python3

import json
import sys
from pathlib import Path

import yaml


def fail(message: str) -> None:
    raise SystemExit(message)


def load_yaml(path: Path) -> dict:
    with path.open(encoding="utf-8") as file:
        return yaml.safe_load(file) or {}


def deep_merge(base: dict, override: dict) -> dict:
    result = base.copy()

    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value

    return result


def main() -> None:
    if len(sys.argv) != 8:
        fail(
            "Usage: generate_preview_values.py BASE_VALUES SERVICES_DIR "
            "MATRIX_JSON PREVIEW_TAG GIT_REVISION ENVIRONMENT OUTPUT"
        )

    base_values_path = Path(sys.argv[1])
    services_path = Path(sys.argv[2])
    matrix = json.loads(sys.argv[3])
    preview_tag = sys.argv[4]
    git_revision = sys.argv[5]
    environment = sys.argv[6]
    output_path = Path(sys.argv[7])

    if environment not in {"dev", "prod"}:
        fail(f"Unsupported environment: {environment}")

    changed_services = {
        entry["service"] for entry in matrix.get("include", [])
    }
    descriptor_paths = sorted(services_path.glob("*/application.yaml"))

    if not descriptor_paths:
        fail(f"No service descriptors found under {services_path}")

    applications = []

    for descriptor_path in descriptor_paths:
        descriptor = load_yaml(descriptor_path)
        service = descriptor.get("service")
        service_directory = descriptor_path.parent.name

        if service != service_directory:
            fail(
                f"{descriptor_path}: service must match directory name "
                f"{service_directory}"
            )

        for field in ("repository", "chart", "version"):
            if not descriptor.get(field):
                fail(f"{descriptor_path}: missing {field}")

        values_file = descriptor_path.parent / "values.yaml"
        if not values_file.is_file():
            fail(f"{descriptor_path}: missing {values_file}")

        environment_values_file = (
            descriptor_path.parent / f"values-{environment}.yaml"
        )
        if not environment_values_file.is_file():
            fail(
                f"{descriptor_path}: missing {environment_values_file}"
            )

        environment_values = load_yaml(environment_values_file)
        environment_image_tag = (
            environment_values.get("image", {}).get("tag")
            or descriptor.get("imageTag", "latest")
        )

        repository = descriptor["repository"]
        applications.append(
            {
                "service": service,
                "repository": repository,
                "chart": descriptor["chart"],
                "version": str(descriptor["version"]),
                "valuesFile": values_file.as_posix(),
                "environmentValuesFile": environment_values_file.as_posix(),
                "targetRevision": git_revision,
                "imageRepository": descriptor.get(
                    "imageRepository",
                    f"{repository}/{service.lower()}",
                ),
                "imageTag": (
                    preview_tag
                    if service in changed_services
                    else environment_image_tag
                ),
            }
        )

    discovered_services = {
        application["service"] for application in applications
    }
    missing_descriptors = sorted(changed_services - discovered_services)

    if missing_descriptors:
        fail(
            "Missing application descriptors for changed services: "
            + ", ".join(missing_descriptors)
        )

    environment_values_path = (
        base_values_path.parent / f"values-{environment}.yaml"
    )
    if not environment_values_path.is_file():
        fail(f"Missing ApplicationSet values: {environment_values_path}")

    generated_values = deep_merge(
        load_yaml(base_values_path),
        load_yaml(environment_values_path),
    )
    generated_values["environment"] = environment
    generated_values["targetRevisionOverride"] = git_revision
    generated_values["applications"] = applications

    with output_path.open("w", encoding="utf-8") as file:
        yaml.safe_dump(generated_values, file, sort_keys=False)


if __name__ == "__main__":
    main()
