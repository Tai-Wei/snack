import json
import os


def main() -> None:
    output_path = os.environ.get("SNACK_OUTPUT_PATH")
    payload = {"message": "hello from SNACK"}
    if output_path:
        with open(output_path, "w", encoding="utf-8") as handle:
            json.dump(payload, handle)
    else:
        print("__SNACK_EMIT__:" + json.dumps(payload))


if __name__ == "__main__":
    main()

