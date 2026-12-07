library(ape)
library(dplyr)

# I've defined some of the more complex functions in a separate file to keep this script cleaner
source(file.path("functions.R"))

leaf_order_file <- file.path("input_data","itol_leaf_order.txt")
named_leaf_order_file <- file.path("input_data","named_itol_leaf_order.txt")


# This table is read in to extract the accesison -> complex mapping
df<-read.csv(file.path("manuscript_tables", "supplementary_table_1.csv"), header = TRUE, sep = ",")

# These are the colours used for iTOL annotations
colour_conf <- list(
  "M. avium complex" = "#1F78B4",
  "M. celatum complex" = "#A6CEE3",
  "M. simiae complex" = "#FF7F00",
  "M. triviale complex" = "#FDBF6F",
  "M. fortuitum complex" = "#33A02C",
  "M. scrofulaceum complex" = "#B2DF8A",
  "M. terrae complex" = "#6be0cd",
  "M. smegmatis complex" = "#CAB2D6",
  "M. chelonae-abscessus complex" = "#cbb196",
  "M. leprae complex" = "#FB9A99",
  "M. tuberculosis complex" = "#FFFF99"
)


create_itol_colour_strip_config(df$accession, df$Tortoli, "Tortoli", colour_conf) %>%
  writeLines(file.path("processed_data", "Tortoli_colour_strip.txt"))

create_itol_colour_strip_config(df$accession, df$Fedrizzi, "Fedrizzi", colour_conf) %>%
  writeLines(file.path("processed_data", "Fedrizzi_colour_strip.txt"))

create_itol_colour_strip_config(df$accession, df$Romagnoli, "Romagnoli", colour_conf) %>%
  writeLines(file.path("processed_data", "Romagnoli_colour_strip.txt"))

# Creating the itol colour strip dataset for literature data
create_itol_colour_strip_config(df$accession, df$complex_literature, "complex_literature_colour_strip", colour_conf) %>%
  writeLines(file.path("processed_data", "complex_literature_colour_strip.txt"))

create_itol_colour_strip_config(df$accession, df$complex_gtdb, "complex_gtdb_colour_strip", colour_conf) %>%
  writeLines(file.path("processed_data", "complex_gtdb_colour_strip.txt"))

create_itol_text_label_config(df$accession, df$species, "species_text_labels") %>%
  writeLines(file.path("processed_data", "species_text_labels.txt"))


##### iTOL Range Annotations #####

# get a list of unique complex names from the complex_gtdb column filtering out empty values
complexes_analysed <- (df %>% select(complex_gtdb) %>% filter(complex_gtdb != "") %>% distinct())$complex_gtdb

# Kind of complex here, we set up a list that maps the complex to accessions. 
complex_to_accession_list <- list()
for (complex_name in complexes_analysed) {
  tmp <- df %>%
    filter(complex_gtdb == complex_name) %>%
    select(accession)
  complex_to_accession_list[[complex_name]] <- tmp$accession
}


# The tree is read in to get the right nodes to define the ranges for the iTOL range dataset. 
tree<-read.tree(file.path("processed_data", "mycobacterium_tree.nwk"))

# Loop over each complex and get the first and last nodes in the range of tip labels for that complex
ranges = list()
for (complex_name in complexes_analysed) {
  ranges[[complex_name]] <- get_first_and_last_nodes_leaf_list(named_leaf_order_file, complex_to_accession_list[[complex_name]])
}

# Creating the itol range dataset
create_itol_range_config(ranges, "complex_gtdb_ranges", colour_conf) %>%
  writeLines(file.path("processed_data", "named_complex_gtdb_ranges.txt"))


# Loop over each complex and get the first and last nodes in the range of tip labels for that complex
ranges = list()
for (complex_name in complexes_analysed) {
  ranges[[complex_name]] <- get_first_and_last_nodes_leaf_list(leaf_order_file, complex_to_accession_list[[complex_name]])
}

# Creating the itol range dataset
create_itol_range_config(ranges, "complex_gtdb_ranges", colour_conf) %>%
  writeLines(file.path("processed_data", "complex_gtdb_ranges.txt"))

