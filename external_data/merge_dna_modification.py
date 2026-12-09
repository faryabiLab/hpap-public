#!/usr/bin/env python3

"""
This script reads both Elisabetta's new JSON file and `dna_modification.json`
and merged them in a new JSON file `new_dna_modification.json`.

If `new_dna_modification.json` looks good, it will overwrite the original
`dna_modification.json` file. This step is NOT included in the script.
"""

import json
import sys


if len(sys.argv) != 2:
    print("ERROR: new JSON file needed")
    print(f"Usage: {sys.argv[0]} new_json_filename")
    sys.exit(1)

# New JSON file (by Elisabetta Manduchi):
new_filename = sys.argv[1]

old_filename = "dna_modification.json"
output_filename = "new_dna_modification.json"
url_prefix = "https://pub-data.faryabilab.com/wugb/"

def read_old_json():
    """
    Read current `dna_modification.json`.
    """

    with open(old_filename) as ifh:
        old_data = json.load(ifh)

    return old_data


def merge_new_json():
    """
    Merge new JSON file's content with the old JSON data.
    """

    merged_data = read_old_json()

    with open(new_filename) as ifo:
        input_list = json.load(ifo)

        for wugb_entry in input_list:
            donor = wugb_entry['name'][0:8]

            # Confirm that donor ID is valid.
            if not donor.startswith('HPAP-'):
                print(f"ERROR: invalid donor ID ({donor_id})")

            assay = wugb_entry['metadata']['assay']
            cell_type = wugb_entry['metadata']['cell_type']

            donor_data = merged_data.setdefault(donor, {})
            donor_data.setdefault(assay, {})
            cell_data = donor_data[assay].setdefault(cell_type, {})

            # Update bigwig data
            path = wugb_entry['url'].removeprefix(url_prefix)
            wugb_entry['path'] = path
            del wugb_entry['url']
            del wugb_entry['showOnHubLoad']
            del wugb_entry['metadata']['donor']
            del wugb_entry['metadata']['cell_type']
            del wugb_entry['metadata']['assay']

            if 'wugb_files' not in donor_data[assay][cell_type]:
                donor_data[assay][cell_type]['wugb_files'] = []

            donor_data[assay][cell_type]['wugb_files'].append(wugb_entry)

    return merged_data

# If the script is run directly:
if __name__ == '__main__':
    merged_data = merge_new_json()

    # Sort the keys (donor IDs) in `merged_data`, then save sorted data
    # to the output file:
    sorted_data = {}
    for k in sorted(merged_data):
        sorted_data[k] = merged_data[k]

    with open(output_filename, 'w') as ofh:
        json.dump(sorted_data, ofh, indent=2)
