from dataclasses import dataclass


@dataclass
class Datapoint:
    timestamp: int
    value: float
