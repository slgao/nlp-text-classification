# Goldstandard datasets

* [curated.csv](curated.csv) - all annotations after they have been peer-reviewed and the false positives removed
    * all following datasets contain only these annotations and not the initial ones
* [balanced](balanced) - dataset with balanced positive/negative samples per topic
    * 50% positive samples
    * 25% negative samples, annotated as another topic
    * 25% negative samples, not annotated as any topic (SENTECE)
* [imbalanced](imbalanced) - dataset with all positive/negative samples per topic; For each topic, contains:
    * All the annotated sentences for the topic
    * All annotated sentences for other topics
    * All non-annotated sentences (belonging to none of the other topics)
* [all-sentences-annotated.csv](all-sentences-annotated.csv) - dataset with all positive/negative 
    samples for all topics
