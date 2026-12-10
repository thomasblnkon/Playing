import argparse
import os
import sys
from pathlib import Path


def read_file(path):
    """Open a file, read its contents, and return them."""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def get_current_directory():
    """Return the current working directory."""
    return os.getcwd()


def _add_converter_package_path() -> None:
    """Add the local ASA-to-SRX converter package to sys.path."""
    here = Path(__file__).resolve().parent
    converter_root = here.parent / "FW_Converter" / "cisco-srx-convertor"
    if converter_root.exists():
        sys.path.insert(0, str(converter_root))


def translate_asa_to_srx(asa_text: str) -> str:
    """Translate ASA configuration text into Juniper SRX set commands."""
    _add_converter_package_path()
    try:
        from asa_to_srx.parser import parse_asa_config
        from asa_to_srx.HOIST_mapper import map_to_srx_set
    except ImportError as exc:
        raise ImportError(
            "Could not import the ASA-to-SRX converter package. "
            "Make sure FW_Converter/cisco-srx-convertor is present relative to this script."
        ) from exc

    cfg = parse_asa_config(asa_text)
    srx_lines = map_to_srx_set(cfg)
    return "\n".join(srx_lines)


def translate_asa_file(input_path: str, output_path: str | None = None) -> str:
    """Translate an ASA config file and optionally save the SRX output."""
    asa_text = read_file(input_path)
    srx_text = translate_asa_to_srx(asa_text)
    if output_path:
        Path(output_path).write_text(srx_text, encoding="utf-8")
    return srx_text


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Open files and optionally translate Cisco ASA configs to Juniper SRX set commands"
    )
    parser.add_argument("--input", "-i", help="Path to the ASA configuration file")
    parser.add_argument("--output", "-o", help="Path to write the SRX output file")
    parser.add_argument("--show-cwd", action="store_true", help="Print the current working directory")
    parser.add_argument("--read", help="Read and print a file path")

    args = parser.parse_args()

    if args.show_cwd:
        print(get_current_directory())
        return

    if args.read:
        print(read_file(args.read))
        return

    if args.input:
        srx_text = translate_asa_file(args.input, args.output)
        if not args.output:
            print(srx_text)
        return

    print("No action specified. Use --input to translate an ASA config or --show-cwd / --read.")


if __name__ == "__main__":
    main()
