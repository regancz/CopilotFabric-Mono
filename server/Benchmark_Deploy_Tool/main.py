import argparse
import os

if __package__:
    from . import deploy_fabric, initialize
else:
    import deploy_fabric
    import initialize


def _default_config_path():
    here = os.path.dirname(os.path.abspath(__file__))
    for name in ("config.yaml", "config.example.yaml"):
        path = os.path.join(here, name)
        if os.path.exists(path):
            return path
    return os.path.join(here, "config.yaml")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Benchmark deploy tool")
    parser.add_argument("--dry-run", action="store_true",
                        help="validate config and print planned commands without connecting")
    parser.add_argument("--config", default=None, help="path to config.yaml")
    args = parser.parse_args(argv)
    config_path = args.config or _default_config_path()
    config_parameters = initialize.read_yaml_config(config_path)

    if args.dry_run:
        for section in ("SSH", "Database", "ConfigPath", "Parameters"):
            if section not in config_parameters:
                raise SystemExit(f"config missing section: {section}")
        print(f"config ok: {config_path}")
        print("planned commands (default run):")
        for command in (deploy_fabric.fabric_deploy_commands("simple")
                        + deploy_fabric.caliper_commands("simple")):
            print(f"  {command}")
        return 0

    ssh_client = initialize.ssh_connect(config_parameters['SSH']['Host'], config_parameters['SSH']['Port'],
                                        config_parameters['SSH']['Username'], config_parameters['SSH']['Password'])
    mysql_connection = initialize.mysql_connect(config_parameters['Database']['Mysql']['Host'],
                                                config_parameters['Database']['Mysql']['Port'],
                                                config_parameters['Database']['Mysql']['User'],
                                                config_parameters['Database']['Mysql']['Password'],
                                                config_parameters['Database']['Mysql']['Database'])
    deploy_fabric.run_fabric(ssh_client, mysql_connection, config_parameters, 'default', '')
    ssh_client.close()
    return 0


if __name__ == "__main__":
    main()
