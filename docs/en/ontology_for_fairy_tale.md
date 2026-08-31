# Ontology for Fairy Tales (e.g., Cinderella)

While RAGU uses the full [NEREL](https://github.com/nerel-ds/NEREL) schema by default, when processing narratives like fairy tales, extracting all 29 entities and 40+ relations might introduce noise. Fairy tales are character-driven, focusing on relationships, magical items, and key plot events.

To get the best Knowledge Graph for a story like *Cinderella*, you can subset the NEREL ontology to the following key entities and relations.

## Entity Types

| Entity type | Description for Fairy Tales | Examples from Cinderella |
|-------------|-----------------------------|--------------------------|
| **PERSON** | The characters in the story | Cinderella, Stepmother, Prince, Fairy Godmother |
| **FAMILY** | Family units or familial groups | The stepfamily, The Royal Family |
| **PROFESSION** | Roles or social statuses | Maid, Prince, King |
| **EVENT** | Key plot points or occurrences | The Royal Ball, fitting the glass slipper |
| **TIME** | Crucial timings and deadlines | Midnight |
| **ORDINAL** | Sequence of events | The "first" dance, the "second" step-sister |
| **FACILITY** | Man-made buildings or structures | The Palace, Cinderella's house |
| **LOCATION** | Broader geographic settings | The Kingdom |
| **PRODUCT** | Significant items, artifacts, or magical objects | Glass Slipper, Pumpkin Carriage, Wand, Ball Gown |

## Relation Types

| Relation type | Description for Fairy Tales | Examples from Cinderella |
|---------------|-----------------------------|--------------------------|
| **RELATIVE** | General family ties | Stepmother - Cinderella |
| **SIBLING** | Sibling connections | Stepsister 1 - Stepsister 2 |
| **PARENT_OF** | Parent-child relations | Stepmother - Stepsisters |
| **SPOUSE** | Marriage ties | Cinderella - Prince (Ending) |
| **PARTICIPANT_IN** | Characters taking part in events | Cinderella attending the Ball |
| **TAKES_PLACE_IN**| Where events happen | The Ball takes place in the Palace |
| **START_TIME** / **END_TIME**| Event boundaries | Magic ends at midnight |
| **LOCATED_IN** | Objects or smaller facilities inside larger ones | The house is in the Kingdom |
| **PLACE_RESIDES_IN**| Where characters live | Cinderella lives in the house |
| **OWNER_OF** | Possession of key items | Cinderella owns the Glass Slipper |
| **INANIMATE_INVOLVED**| Objects crucial to an event | The Glass Slipper involved in the fitting event |

---

### How to use this subset

You can override the default types by passing custom lists to your `ArtifactsExtractorLLM`:

```python
from ragu.triplet.extractors import ArtifactsExtractorLLM

fairy_tale_entities = [
    "PERSON (a human being, including full names and nicknames)",
    "FAMILY (a family name or a family as a social unit)",
    "PROFESSION (a job title or occupation)",
    "EVENT (a named event or a concrete occurrence)",
    "TIME (a time expression)",
    "ORDINAL (an ordinal number)",
    "FACILITY (a man‑made structure)",
    "LOCATION (a geographic location)",
    "PRODUCT (a significant item, artifact, or magical object)"
]

# Provide your custom lists to the extractor
extractor = ArtifactsExtractorLLM(
    entity_types=fairy_tale_entities,
    # relation_types=fairy_tale_relations,
)
```
