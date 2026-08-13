import json

from context_engineering.cli import main


def test_assemble_command_outputs_an_auditable_bundle(tmp_path, capsys) -> None:
    input_path = tmp_path / "items.json"
    input_path.write_text(
        json.dumps(
            [
                {
                    "id": "repo-map",
                    "content": "The package uses a src layout.",
                    "provenance": {"source": "README.md"},
                    "estimated_tokens": 8,
                }
            ]
        ),
        encoding="utf-8",
    )

    main(["assemble", str(input_path), "--query", "How is it laid out?", "--budget", "20"])

    payload = json.loads(capsys.readouterr().out)
    assert payload["query"] == "How is it laid out?"
    assert payload["items"][0]["id"] == "repo-map"
    assert payload["used_tokens"] == 8
