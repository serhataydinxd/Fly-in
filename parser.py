"""Read the Fly-in configuration file."""

import typing

from pydantic import ValidationError

from map import Connection, Hub, HubType, Map, ZoneType


class ConfigError(Exception):
    """Error raised when the configuration file is not valid."""


KEY_LIST: dict[str, type] = {
    "nb_drones": int,
    "start_hub": str,
    "end_hub": str,
    "hub": str,
    "connection": str,
}

REQUIRED_KEYS: set[str] = {"nb_drones", "start_hub", "end_hub"}


class Parser:
    """Read configuration records and report input errors."""

    def parse_metadata(self, value: str) -> tuple[str, dict[str, str]]:
        """Separate record fields from an optional bracketed metadata block."""
        metadata: dict[str, str] = {}
        if "[" not in value:
            if "]" in value:
                raise ConfigError("Invalid metadata brackets")
            return value.strip(), metadata

        fields, tags = value.split("[", 1)
        tags = tags.strip()
        if not tags.endswith("]") or "[" in tags or "]" in tags[:-1]:
            raise ConfigError("Invalid metadata brackets")
        for tag in tags[:-1].split():
            if tag.count("=") != 1:
                raise ConfigError(f"Invalid metadata: {tag}")
            key, item = tag.split("=", 1)
            if not key or not item:
                raise ConfigError(f"Invalid metadata: {tag}")
            if key in metadata:
                raise ConfigError(f"Duplicate metadata key: {key}")
            metadata[key] = item
        return fields.strip(), metadata

    def parse_hub(self, prefix: str, value: str) -> Hub:
        """Parse a hub's fields and metadata into a Hub.

        Args:
            prefix: hub, start_hub, or end_hub without the colon.
            value: Record contents after the colon.

        Raises:
            ConfigError: If fields, metadata, or model values are invalid.
        """
        roles = {
            "hub": HubType.NORMAL,
            "start_hub": HubType.START,
            "end_hub": HubType.END,
        }
        if prefix not in roles:
            raise ConfigError(f"Invalid hub prefix: {prefix}")
        fields, metadata = self.parse_metadata(value)
        parts = fields.split()
        if len(parts) != 3:
            raise ConfigError("Expected hub name and two integer coordinates")
        name, x, y = parts
        if "-" in name:
            raise ConfigError(f"Hub name cannot contain dashes: {name}")
        for key in metadata:
            if key not in ("zone", "color", "max_drones"):
                raise ConfigError(f"Unknown hub metadata: {key}")
        try:
            coords = (int(x), int(y))
            zone = ZoneType(metadata.get("zone", "normal"))
            capacity = 1
            if prefix == "hub":
                capacity = int(metadata.get("max_drones", "1"))
            return Hub(
                name=name,
                coords=coords,
                role=roles[prefix],
                zone=zone,
                color=metadata.get("color"),
                capacity=capacity,
            )
        except (ValueError, ValidationError) as e:
            raise ConfigError(f"Invalid hub {name}: {e}") from e

    def parse_connection(self, value: str) -> Connection:
        """Parse endpoint names and metadata into a Connection.

        Args:
            value: Record contents after the connection prefix and colon.

        Raises:
            ConfigError: If endpoint syntax, metadata, or capacity is invalid.
        """
        fields, metadata = self.parse_metadata(value)
        parts = fields.split("-")
        if len(parts) != 2:
            raise ConfigError("Expected connection endpoints as name1-name2")
        first, second = parts
        if not first or not second:
            raise ConfigError("Connection endpoints cannot be empty")
        if any(char.isspace() for char in first + second):
            raise ConfigError("Connection endpoints cannot contain whitespace")
        for key in metadata:
            if key != "max_link_capacity":
                raise ConfigError(f"Unknown connection metadata: {key}")
        try:
            capacity = int(metadata.get("max_link_capacity", "1"))
            return Connection(
                endpoints=(first, second),
                capacity=capacity,
            )
        except (ValueError, ValidationError) as e:
            raise ConfigError(f"Invalid connection {fields}: {e}") from e

    def parse_value(self, input_type: type, check_value: str) -> typing.Any:
        """Convert one configuration value to the requested type.

        Args:
            input_type: Type to convert the value to.
            check_value: Value to convert.

        Returns:
            Converted value.

        Raises:
            ConfigError: If the conversion fails.
        """
        if input_type is int:
            try:
                return int(check_value)
            except ValueError:
                raise ConfigError(f"Cannot convert to int: {check_value}")

        if input_type is bool:
            if check_value.lower() == "false":
                return False
            if check_value.lower() == "true":
                return True
            raise ConfigError(f"Invalid boolean representation: {check_value}")

        if input_type is str:
            if check_value:
                return check_value
            raise ConfigError("String cannot be empty")

        if input_type is tuple:
            values = check_value.split(",")
            if len(values) != 2:
                raise ConfigError(f"Invalid coordinates: {check_value}")
            try:
                return (int(values[0].strip()), int(values[1].strip()))
            except ValueError:
                raise ConfigError(f"Invalid coordinates: {check_value}")

        raise ConfigError("Unsupported configuration type")

    def parse(self, path: str) -> Map:
        """Read and validate a Fly-in map in file order.

        Args:
            path: Config file to read.

        Returns:
            Validated map containing hubs and connections.

        Raises:
            ConfigError: If the file cannot be read or contains bad input.
        """
        config: dict[str, typing.Any] = {}
        hubs: dict[str, Hub] = {}
        connections: list[Connection] = []
        connection_keys: set[frozenset[str]] = set()
        try:
            with open(path, "r") as f:
                for line_number, line in enumerate(f, 1):
                    line = line.split("#", 1)[0].strip()
                    if not line or line.startswith("#"):
                        continue
                    if ":" not in line:
                        raise ConfigError(
                            f"Invalid syntax on line {line_number}: {line}"
                        )
                    key, value = line.split(":", 1)
                    key = key.strip()
                    value = value.strip()
                    if key not in KEY_LIST:
                        raise ConfigError(
                            f"Unknown key on line {line_number}: {key}"
                        )
                    if not config and key != "nb_drones":
                        raise ConfigError(
                            f"Line {line_number}: expected nb_drones first"
                        )
                    if key in REQUIRED_KEYS and key in config:
                        raise ConfigError(
                            f"Duplicate key on line {line_number}: {key}"
                        )
                    try:
                        if key == "nb_drones":
                            count = self.parse_value(int, value)
                            if count <= 0:
                                raise ConfigError(
                                    "Drone count must be positive"
                                )
                            config[key] = count
                        elif key == "connection":
                            connection = self.parse_connection(value)
                            for name in connection.endpoints:
                                if name not in hubs:
                                    raise ConfigError(
                                        f"Hub not previously defined: {name}"
                                    )
                            endpoints = frozenset(connection.endpoints)
                            if endpoints in connection_keys:
                                raise ConfigError("Duplicate connection")
                            connection_keys.add(endpoints)
                            connections.append(connection)
                        else:
                            hub = self.parse_hub(key, value)
                            if hub.name in hubs:
                                raise ConfigError(
                                    f"Duplicate hub name: {hub.name}"
                                )
                            hubs[hub.name] = hub
                            if key in ("start_hub", "end_hub"):
                                config[key] = hub.name
                    except ConfigError as e:
                        raise ConfigError(f"Line {line_number}: {e}")
        except OSError as e:
            raise ConfigError(f"Cannot read configuration file: {e}")

        missing = REQUIRED_KEYS - set(config)
        if missing:
            names = ", ".join(sorted(missing))
            raise ConfigError(f"Missing mandatory keys: {names}")
        try:
            return Map(
                nb_drones=config["nb_drones"],
                hubs=hubs,
                connections=connections,
                start_hub=config["start_hub"],
                end_hub=config["end_hub"],
            )
        except ValidationError as e:
            raise ConfigError(f"Invalid map: {e}") from e
