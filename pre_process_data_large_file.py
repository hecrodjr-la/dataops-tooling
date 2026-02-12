#!/usr/bin/env python3

import csv
from pathlib import Path
import argparse


def split_csv_with_validation(
    
    input_file: str,
    output_dir: str,
    rows_per_file: int,
    delimiter: str = ",",
    quotechar: str = '"'
):
    input_path = Path(input_file)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    bad_rows_path = output_path / "bad_rows.csv"

    file_count = 1
    row_count_in_chunk = 0
    total_rows = 0
    bad_row_count = 0

    with open(input_path, "r", encoding="utf-8", newline="") as infile, \
         open(bad_rows_path, "w", encoding="utf-8", newline="") as badfile:

        reader = csv.reader(infile, delimiter=delimiter, quotechar=quotechar)
        bad_writer = csv.writer(badfile)

        header = next(reader)
        expected_columns = len(header)

        # Write header for bad rows file
        bad_writer.writerow(["original_row_number", "error_reason"] + header)

        outfile = None
        writer = None

        for row_number, row in enumerate(reader, start=2):  # start=2 because header is row 1
            total_rows += 1

            try:
                if len(row) != expected_columns:
                    raise ValueError(
                        f"Column count mismatch (expected {expected_columns}, got {len(row)})"
                    )

                # Start new chunk file if needed
                if row_count_in_chunk == 0:
                    if outfile:
                        outfile.close()

                    output_filename = output_path / f"part_{file_count:05d}.csv"
                    outfile = open(output_filename, "w", encoding="utf-8", newline="")
                    writer = csv.writer(
                        outfile,
                        delimiter=delimiter,
                        quotechar=quotechar,
                        quoting=csv.QUOTE_MINIMAL
                    )

                    writer.writerow(header)
                    print(f"Creating {output_filename}")

                    file_count += 1

                writer.writerow(row)
                row_count_in_chunk += 1

                if row_count_in_chunk >= rows_per_file:
                    row_count_in_chunk = 0

            except Exception as e:
                bad_row_count += 1
                bad_writer.writerow([row_number, str(e)] + row)

        if outfile:
            outfile.close()

    print("\nProcessing complete.")
    print(f"Total rows processed: {total_rows}")
    print(f"Bad rows found: {bad_row_count}")
    print(f"Total chunk files created: {file_count - 1}")
    print(f"Bad rows written to: {bad_rows_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Split large CSV file and log bad rows.")
    parser.add_argument("input_file", help="Path to input CSV file")
    parser.add_argument("output_dir", help="Directory to store split files")
    parser.add_argument("rows_per_file", type=int, help="Number of rows per output file")
    parser.add_argument("--delimiter", default=",", help="CSV delimiter (default: ,)")
    parser.add_argument("--quotechar", default='"', help='CSV quote character (default: ")')

    args = parser.parse_args()

    split_csv_with_validation(
        input_file=args.input_file,
        output_dir=args.output_dir,
        rows_per_file=args.rows_per_file,
        delimiter=args.delimiter,
        quotechar=args.quotechar
    )