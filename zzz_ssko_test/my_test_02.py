"""RAGU knowledge-graph build and local-search example.

Converted from ``my_test_02.ipynb`` into a standalone Python script.

Example:
    python my_test_02.py \
        --project-root "C:/path/to/RAGU" \
        --corpus-dir "C:/path/to/RAGU/un_corpus" \
        --query "How did Cinderella reach her happy ending?"

Environment variables required:
    OPENAI_API_KEY
Optional:
    OPENAI_BASE_URL
"""

from __future__ import annotations

import argparse
import asyncio
import os
import shutil
import sys
from pathlib import Path
from typing import Sequence

import pandas as pd
from dotenv import load_dotenv


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build a RAGU knowledge graph from text files and run local search."
    )
    parser.add_argument(
        "--project-root",
        type=Path,
        default=None,
        help="RAGU project root. Added to sys.path before importing ragu.",
    )
    parser.add_argument(
        "--corpus-dir",
        type=Path,
        default=Path("un_corpus"),
        help="Directory containing .txt corpus files (default: un_corpus).",
    )
    parser.add_argument(
        "--storage-dir",
        type=Path,
        default=Path("ragu_working_dir/preview_knowledge_graph"),
        help="Directory used for graph artifacts.",
    )
    parser.add_argument(
        "--query",
        default="How did Cinderella reach her happy ending?",
        help="Question to ask after building the graph.",
    )
    parser.add_argument(
        "--language",
        default="english",
        help="RAGU processing language (default: english).",
    )
    parser.add_argument(
        "--llm-model",
        default="gpt-4o-mini",
        help="OpenAI chat model name.",
    )
    parser.add_argument(
        "--embedding-model",
        default="text-embedding-3-large",
        help="OpenAI embedding model name.",
    )
    parser.add_argument(
        "--embedding-dim",
        type=int,
        default=3072,
        help="Embedding vector dimension.",
    )
    parser.add_argument(
        "--keep-storage",
        action="store_true",
        help="Do not delete an existing storage directory before building.",
    )
    return parser.parse_args()


def configure_import_path(project_root: Path | None) -> None:
    if project_root is None:
        return

    resolved = project_root.expanduser().resolve()
    if not resolved.exists():
        raise FileNotFoundError(f"RAGU project root does not exist: {resolved}")

    root_str = str(resolved)
    if root_str not in sys.path:
        sys.path.insert(0, root_str)


def validate_environment() -> None:
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError(
            "OPENAI_API_KEY is not set. Add it to the environment or a .env file."
        )


def print_document_summary(corpus_dir: Path, docs: Sequence[str]) -> None:
    text_files = sorted(corpus_dir.glob("*.txt"))
    rows: list[dict[str, object]] = []

    for index, text in enumerate(docs):
        filename = text_files[index].name if index < len(text_files) else f"document_{index + 1}"
        rows.append(
            {
                "File": filename,
                "Characters": len(text),
                "Preview": text[:150].replace("\n", " ") + ("..." if len(text) > 150 else ""),
            }
        )

    print("\nLoaded documents:")
    if rows:
        print(pd.DataFrame(rows).to_string(index=False))
    else:
        print("No documents loaded.")


async def main() -> None:
    args = parse_args()

    load_dotenv()
    configure_import_path(args.project_root)
    validate_environment()

    # Imports occur after sys.path configuration so a local RAGU checkout can be used.
    from ragu import (  # pylint: disable=import-outside-toplevel
        BuilderArguments,
        KnowledgeGraph,
        LocalSearchEngine,
        Settings,
        SimpleChunker,
        TwoStageArtifactsExtractorLLM,
    )
    from ragu.common.logger import logger  # pylint: disable=import-outside-toplevel
    from ragu.common.prompts import ICLConfig  # pylint: disable=import-outside-toplevel
    from ragu.models.embedder import EmbedderOpenAI  # pylint: disable=import-outside-toplevel
    from ragu.models.llm import LLMOpenAI  # pylint: disable=import-outside-toplevel
    from ragu.models.openai import CachedAsyncOpenAI  # pylint: disable=import-outside-toplevel
    from ragu.search_engine.local_search import LocalParams  # pylint: disable=import-outside-toplevel
    from ragu.utils.ragu_utils import read_text_from_files  # pylint: disable=import-outside-toplevel

    logger.remove()
    logger.add(sys.stdout, level="INFO")

    corpus_dir = args.corpus_dir.expanduser().resolve()
    storage_dir = args.storage_dir.expanduser().resolve()

    if not corpus_dir.is_dir():
        raise FileNotFoundError(f"Corpus directory does not exist: {corpus_dir}")
    if not any(corpus_dir.glob("*.txt")):
        raise FileNotFoundError(f"No .txt files found in corpus directory: {corpus_dir}")

    Settings.storage_folder = str(storage_dir)
    Settings.language = args.language

    if not args.keep_storage:
        shutil.rmtree(storage_dir, ignore_errors=True)

    client = CachedAsyncOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL"),
        api_key=os.environ["OPENAI_API_KEY"],
        rate_min_delay=2,
        rate_max_simultaneous=1,
        retry_times_sec=(1, 2, 4, 8, 16),
        cache="./llm_cache",
        debug_errors_storage="./llm_debug",
    )

    llm = LLMOpenAI(client=client, model_name=args.llm_model)
    embedder = EmbedderOpenAI(
        client=client,
        model_name=args.embedding_model,
        dim=args.embedding_dim,
    )
    logger.info(
        "LLM: %s | Embedder: %s | dim=%s",
        llm.model_name,
        embedder.model_name,
        embedder.dim,
    )

    chunker = SimpleChunker(max_chunk_size=1000)

    icl_config = ICLConfig(enabled=True, num_examples=2)
    artifact_extractor = TwoStageArtifactsExtractorLLM(
        llm=llm,
        embedder=embedder,
        icl_config=icl_config,
        do_entity_validation=True,
        do_relation_validation=True,
    )

    builder_settings = BuilderArguments(
        use_llm_summarization=True,
        use_clustering=False,
        build_only_vector_context=False,
        make_community_summary=True,
        remove_isolated_nodes=True,
    )

    knowledge_graph = KnowledgeGraph(
        llm=llm,
        embedder=embedder,
        chunker=chunker,
        artifact_extractor=artifact_extractor,
        builder_settings=builder_settings,
    )

    docs = read_text_from_files(str(corpus_dir))
    if not docs:
        raise RuntimeError(f"RAGU did not load any documents from: {corpus_dir}")

    print_document_summary(corpus_dir, docs)

    print("\nBuilding knowledge graph...")
    await knowledge_graph.build_from_docs(docs)

    local_search = LocalSearchEngine(
        llm=llm,
        knowledge_graph=knowledge_graph,
        embedder=embedder,
        tokenizer_model=args.llm_model,
    )
    params = LocalParams(use_summary=True, use_chunks=True)

    print(f"\nQuestion: {args.query}")
    local_answer = await local_search.query(args.query, params=params)
    print("\nAnswer:")
    print(local_answer.response)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nCancelled by user.", file=sys.stderr)
        raise SystemExit(130) from None
    except Exception as exc:  # Show a concise error instead of a notebook traceback wall.
        print(f"\nError: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
