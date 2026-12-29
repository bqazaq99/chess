"""Для повторной замены логинов: python -m src.prepare games.csv copy.csv"""
import csv
import sys

def prepare(source, dest):
    players = {}
    games = {}
    with open(source, encoding='utf-8-sig', newline='') as f, open(
            dest, 'x', encoding='utf-8', newline='') as out:
        reader = csv.DictReader(f)
        writer = csv.DictWriter(out, reader.fieldnames, lineterminator='\n')
        writer.writeheader()
        for row in reader:
            row['id'] = games.setdefault(row['id'], len(games)+1)
            for key in ['white_id', 'black_id']:
                row[key] = players.setdefault(row[key], len(players)+1)
            writer.writerow(row)

if __name__ == '__main__':
    prepare(sys.argv[1], sys.argv[2])
