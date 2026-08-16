import nbformat
from nbformat.v4 import new_notebook, new_code_cell

nb = new_notebook()

cell1 = new_code_cell("""import asyncio
import os
import sys
import shutil
from pathlib import Path
from dotenv import load_dotenv
import nest_asyncio

nest_asyncio.apply()

load_dotenv()

import pandas as pd
from IPython.display import display, HTML, IFrame
# from google.colab import userdata # 로컬 환경이므로 주석 처리

# RAGU imports
from ragu.common.logger import logger
logger.remove()
logger.add(sys.stdout, level="INFO")

from ragu import (
    SimpleChunker,
    KnowledgeGraph,
    BuilderArguments,
    Settings,
    LocalSearchEngine,
    GlobalSearchEngine,
    NaiveSearchEngine,
    MixSearchEngine,
    TwoStageArtifactsExtractorLLM,
)
from ragu.common.prompts import ICLConfig
from ragu.models.embedder import EmbedderOpenAI
from ragu.models.llm import LLMOpenAI
from ragu.models.openai import CachedAsyncOpenAI
from ragu.utils.ragu_utils import read_text_from_files
""")

cell2 = new_code_cell("""# - Configuration
Settings.storage_folder = "ragu_working_dir/preview_knowledge_graph"
Settings.language = "english"

# Clean previous build for a fresh start
shutil.rmtree(Settings.storage_folder, ignore_errors=True)

# - LLM setup
client = CachedAsyncOpenAI(
    base_url=os.environ.get('OPENAI_BASE_URL'), # userdata.get() 대신 로컬의 환경 변수 사용
    api_key=os.environ.get('OPENAI_API_KEY'),   # userdata.get() 대신 로컬의 환경 변수 사용
    rate_min_delay=2,
    rate_max_simultaneous=1,
    retry_times_sec=(1, 2, 4, 8, 16),
    cache='./llm_cache',
    debug_errors_storage='./llm_debug',
)

llm = LLMOpenAI(
    client=client,
    model_name="gpt-4o-mini",
)
embedder = EmbedderOpenAI(
    client=client,
    model_name="text-embedding-3-small", # "gte-multilingual-base",
    dim=1536,
)

logger.info(f"LLM: {llm.model_name} | Embedder: {embedder.model_name} | dim={embedder.dim}")
""")

cell3 = new_code_cell("""# - RAGU setup

# Initialize chunker
chunker = SimpleChunker(max_chunk_size=1000)

# Set up artifact extractor
icl_config = ICLConfig(
    enabled=True,
    num_examples=2,
)

artifact_extractor = TwoStageArtifactsExtractorLLM(
    llm=llm,
    embedder=embedder,
    icl_config=icl_config,
    do_entity_validation=True,
    do_relation_validation=True,
)

# Configure builder settings
builder_settings = BuilderArguments(
    use_llm_summarization=True,
    use_clustering=False,
    build_only_vector_context=False,
    make_community_summary=True,
    remove_isolated_nodes=True,
)

# Build knowledge graph
knowledge_graph = KnowledgeGraph(
    llm=llm,
    embedder=embedder,
    chunker=chunker,
    artifact_extractor=artifact_extractor,
    builder_settings=builder_settings,
)

# Initialize Local Search Engine
local_search = LocalSearchEngine(
    llm=llm,
    knowledge_graph=knowledge_graph,
    embedder=embedder,
    tokenizer_model="gpt-4o-mini",
)
""")

cell4 = new_code_cell("""corpus_dir = Path("un_corpus")""")

cell5 = new_code_cell("""docs = read_text_from_files(str(corpus_dir))

rows = []
for fpath, text in zip(sorted(corpus_dir.glob("*.txt")), docs):
    rows.append({
        "File": fpath.name,
        "Characters": len(text),
        "Preview": text[:150].replace("\\n", " ") + "..."
    })

print("\\nLoaded Documents:")
display(pd.DataFrame(rows))
""")

nb.cells.extend([cell1, cell2, cell3, cell4, cell5])

with open('/home/jeff3/pro-antigravity/graphRAG/RAGU/zzz_ssko_test/my_test_02.ipynb', 'w', encoding='utf-8') as f:
    nbformat.write(nb, f)
