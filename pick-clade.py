import ete3 
import re
import argparse
import json

parser = argparse.ArgumentParser(description="Pick clade from tree based on complex assignments")
parser.add_argument("--tree", required=True, help="Path to the input tree file")
parser.add_argument("--config", required=True, help="Path to the configuration JSON file")
parser.add_argument("--metadata", required=True, help="Path to the metadata CSV file")
parser.add_argument("--output", required=True, help="Path to the output CSV file")
args = parser.parse_args()

tree_string = open(args.tree).read().strip().replace("'100-g__Mycobacterium'","")
tree = ete3.Tree(tree_string)


import pandas as pd
meta = pd.read_csv(args.metadata)
lookup = {}
species_lookup = {}
official_species = []
for i,row in meta.iterrows():
    lookup[row['accession']] = row['complex_literature'] if pd.notna(row['complex_literature']) else 'other'
    species_lookup[row['accession']] = row['species'] if pd.notna(row['species']) else 'other'
    # check if matches Mycobacterium sp[0-9]+
    if re.match(r'Mycobacterium sp[0-9]+', row['species']):
        pass
    elif row['species'][-2:] in ('_A', '_B', '_C', '_D'):
        pass
    else:
        official_species.append(row['accession'])


complex_assignments = []

config = json.load(open(args.config))
for anchor_species,target in config.items():

    # anchor_species = 'Mycobacterium leprae'
    # target = "M. leprae complex"
    anchor_accession = [acc for acc, sp in species_lookup.items() if sp == anchor_species][0]

    anchor_node = node = tree & anchor_accession
    complex_accessions_from_lit = [acc for acc, comp in lookup.items() if comp == target]
    node = anchor_node
    i = 0
    associated_species_captured = []
    non_associated_species_captured = []
    print(node)
    chosen_node = node
    while True:
        if i>100: break

        next_internal_node = node.get_ancestors()[0]
        internal_node_children = [acc for acc in next_internal_node.get_leaf_names() if acc in official_species]
        species_in_clade = [species_lookup[acc] for acc in internal_node_children]
        tmp_associated_species_captured = [species_lookup[acc] for acc in internal_node_children if lookup[acc] == target]
        tmp_non_associated_species_captured = [species_lookup[acc] for acc in internal_node_children if lookup[acc] != target]

        associated_species_growth = len(tmp_associated_species_captured) - len(associated_species_captured)
        non_associated_species_growth = len(tmp_non_associated_species_captured) - len(non_associated_species_captured)

        if associated_species_growth > 0:
        # if True:
            associated_species_growth_percentage = (len(tmp_associated_species_captured) / len(associated_species_captured) * 100) - 100 if len(associated_species_captured) > 0 else pd.NA
            non_associated_species_growth_percentage = (len(tmp_non_associated_species_captured) / len(non_associated_species_captured) * 100) - 100 if len(non_associated_species_captured) > 0 else pd.NA
            print(f"Iteration {i}: Associated species growth detected")
            print(f"Associated species captured: {len(tmp_associated_species_captured)}")
            print(f"Non-associated species captured: {len(tmp_non_associated_species_captured)}")

            print(f"Iteration {i}: Associated species growth: {associated_species_growth} ({associated_species_growth_percentage:.2f}%), Non-associated species growth: {non_associated_species_growth} ({non_associated_species_growth_percentage:.2f}%)")
            associated_species_captured = tmp_associated_species_captured
            non_associated_species_captured = tmp_non_associated_species_captured
            if associated_species_growth < non_associated_species_growth:
                print(f"Iteration {i}: Non-associated species growth is higher than associated species growth.")
                break
            print(f"Iteration {i}: Chosen node updated to current node.")
            chosen_node = next_internal_node
        if next_internal_node.is_root():
            print(f"Iteration {i}: Reached the root of the tree.")
            break



        i += 1
        node = next_internal_node




    print(chosen_node.get_leaf_names())
    for acc in chosen_node.get_leaf_names():
        complex_assignments.append({
            "species": species_lookup[acc],
            "complex": target,
            "accession": acc,
        })


complex_assignments_df = pd.DataFrame(complex_assignments)
complex_assignments_df.to_csv(args.output, index=False)
