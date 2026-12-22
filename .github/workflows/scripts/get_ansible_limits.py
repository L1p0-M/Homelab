import os
from argparse import ArgumentParser
from pathlib import Path as pathlibpath


def process_input(changed_dirs):
    if any(dirs.startswith("ansible") for dirs in changed_dirs) or not changed_dirs:
        return ""

    hosts = set()
    for dir in changed_dirs:
        print(f"Processing directory: {dir}")
        parts = pathlibpath(dir).parts
        if not any("Configs" == part for part in parts):
            continue
        if len(parts) >= 2:  # NODE/VM/Configs/
            folder_name = parts[1]
            vm_name = folder_name.replace("_", "-")
            if vm_name:
                hosts.add(vm_name)
    if hosts:
        limits = ",".join(sorted(hosts))
        return f"--limit {limits} --tags docker_host"
    else:
        return "--limit docker_hosts --tags docker_host"


def set_github_output(args):
    try:
        print(f"Setting github output to: {args}")
        if os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a") as f:
                f.write(f"args={args}\n")
                print("Github output is set!")

    except Exception as e:
        print(f"Error while writing to github output: {e}")
        exit(1)


if __name__ == "__main__":
    parser = ArgumentParser(description="Get changed ansible limits from changed directories.")
    parser.add_argument("changed_dirs", nargs="+", help="List of changed directories.")
    args = parser.parse_args()
    print(f"Changed directories: {args.changed_dirs}")
    try:
        if args.changed_dirs != []:
            output_args = process_input(args.changed_dirs)
            set_github_output(output_args)
            exit(0)
        else:
            print("No changed directories provided or no changes detected.")
            set_github_output("")
            exit(0)
    except Exception as e:
        print(f"Error while processing input: {e}")
        exit(1)
