
<h1 align="center">RAGU: Retrieval-Augmented Graph Utility</h1>

<h3 align="center">Turn text into a knowledge graph and query it.

---

<p align="center">
<img src="https://raw.githubusercontent.com/RaguTeam/RAGU/main/assets/ragu_image.jpg" alt="RAGU logo" width="600" />
</p>

<h4 align="center">
  <a href="https://github.com/RaguTeam/RAGU/blob/main/LICENSE">
    <img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="RAGU is under the MIT license." alt="RAGU"/>
  </a>
  <img src="https://img.shields.io/badge/python->=3.10-blue">
</h4>

<h4 align="center">
  <a href="#install">Install</a> |
  <a href="#quickstart">Quickstart</a>
</h4>

---


## Overview

RAGU builds a knowledge graph from raw text and answers questions over it. It is
built to move from a laptop to a server without rewrites, and to give you more
than one way to retrieve.

- **Retrieval that fits the question.** Local graph neighborhoods, global
  community summaries, naive chunk-vector RAG, and a mix engine — with query
  planning and optional token-by-token streaming.
- **Reason over structure, not just chunks.** Extraction yields `Entity` and
  `Relation` typed by the NEREL ontology (29 entity, 49 relation types), then
  Leiden community detection clusters the graph — so you can ask broad, thematic
  questions, not only nearest-neighbor lookups.
- **Async by design.** Batched embeddings, batched vector queries, and
  rate-limited LLM clients throughout.


Partially based on [nano-graphrag](https://github.com/gusye1234/nano-graphrag/tree/main)

Our huggingface community is [here](https://huggingface.co/RaguTeam/)

### Conceptual documentation

- [RAGU components and methodology (EN)](docs/en/ragu_components.md) | [RU](docs/ru/ragu_components.md)
- [NEREL ontology (EN)](docs/en/ontology.md) | [RU](docs/ru/ontology.md)
- [RAGU-lm extraction model (EN)](docs/en/ragu_lm.md) | [RU](docs/ru/ragu_lm.md)

### Module documentation

- [Package facade](ragu/README.md)
- [Chunking](ragu/chunker/README.md)
- [Common settings, prompts, and utilities](ragu/common/README.md)
- [Prompt schemas and templates](ragu/common/prompts/README.md)
- [Graph construction and index](ragu/graph/README.md)
- [Models, embedders, sparse embedders, and rerankers](ragu/models/README.md)
- [Search engines](ragu/search_engine/README.md)
- [Storage contracts and adapters](ragu/storage/README.md)
- [Graph storage adapters](ragu/storage/graph_storage_adapters/README.md)
- [Vector DB adapters](ragu/storage/vdb_storage_adapters/README.md)
- [Triplet/entity-relation extraction](ragu/triplet/README.md)
- [Utilities](ragu/utils/README.md)

---

## Install
RAGU 도 역시 uv 로 빌드하면 됩니다. 

zzz_ssko_test 밑에 "설치절차.ipynb" 파일에 전체 명령어가 들어 있습니다.

그리고 NEREL 스키마의 문제로 
ragu/triplet/types.py 에 FAIRY_TALE_ENTITY_TYPES 와 FAIRY_TALE_RELATION_TYPES 를 추가하였습니다.
my_test*.py 와 my_test*.ipynb 에 제가 실험한 내용이 있습니다.
신데렐라를 위 fairy tale 스키마로 entity 와 relation 을 추출하였고...
docs/en/ontology_for_fairy_tale.md 참조하세요.
```
