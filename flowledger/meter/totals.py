from dataclasses import dataclass


@dataclass
class Totals:
    rows: int = 0
    known_rows: int = 0
    observed_octets: int = 0
    observed_packets: int = 0
    known_estimated_octets: int = 0
    known_estimated_packets: int = 0

    def add(self, row):
        self.rows += 1
        self.observed_octets += row['octets']
        self.observed_packets += row['packets']
        if row['sampling'] is not None:
            rate = row['sampling']['rate']
            self.known_rows += 1
            self.known_estimated_octets += rate * row['octets']
            self.known_estimated_packets += rate * row['packets']

    def report(self):
        complete = self.rows == self.known_rows
        return {**vars(self), 'estimated_octets': self.known_estimated_octets if complete else None,
                'estimated_packets': self.known_estimated_packets if complete else None}
