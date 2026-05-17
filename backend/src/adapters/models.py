from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class RunnerRequirement:
    kind: str
    requirements: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class CompletionSignalDefinition:
    kind: str
    required: bool = True
    config: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class AdapterCapability:
    name: str
    version: str
    parameter_schema: dict[str, Any] = field(default_factory=dict)
    runner: RunnerRequirement = field(
        default_factory=lambda: RunnerRequirement(kind="manual")
    )
    completion_signals: list[CompletionSignalDefinition] = field(default_factory=list)
    command_templates: list[str] = field(default_factory=list)
    working_directory_template: str | None = None
    outputs: dict[str, Any] = field(default_factory=dict)
    retry_policy: dict[str, Any] = field(default_factory=dict)
    restart_policy: dict[str, Any] = field(default_factory=dict)
    examples: list[dict[str, Any]] = field(default_factory=list)

    def to_document(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "version": self.version,
            "parameterSchema": self.parameter_schema,
            "runner": {
                "kind": self.runner.kind,
                "requirements": self.runner.requirements,
            },
            "completionSignals": [
                {
                    "kind": signal.kind,
                    "required": signal.required,
                    "config": signal.config,
                }
                for signal in self.completion_signals
            ],
            "commandTemplates": self.command_templates,
            "workingDirectoryTemplate": self.working_directory_template,
            "outputs": self.outputs,
            "retryPolicy": self.retry_policy,
            "restartPolicy": self.restart_policy,
            "examples": self.examples,
        }
