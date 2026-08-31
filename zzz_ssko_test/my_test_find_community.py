import asyncio
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
# RAGU 프로젝트 경로를 시스템에 추가 (경로에 맞게 수정)
RAGU_ROOT = "/home/jeff3/pro-antigravity/graphRAG/RAGU"
if RAGU_ROOT not in sys.path:
    sys.path.insert(0, RAGU_ROOT)
from ragu import (
    KnowledgeGraph,
    Settings,
    BuilderArguments,
)
from ragu.models.llm import LLMOpenAI
from ragu.models.openai import CachedAsyncOpenAI
async def main():
    load_dotenv()
    
    # 1. 대상 디렉토리 설정 (여기에 있는 기존 그래프를 불러옵니다)
    storage_dir = "/home/jeff3/pro-antigravity/graphRAG/RAGU/zzz_ssko_test/ragu_working_dir/preview_knowledge_graph"
    Settings.storage_folder = storage_dir
    
    print(f"[{storage_dir}] 에서 데이터를 불러옵니다...")
    # 2. LLM 설정 (커뮤니티 요약(Summarization)을 위해 LLM이 필요합니다)
    client = CachedAsyncOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL"),
        api_key=os.environ["OPENAI_API_KEY"],
        cache="./llm_cache",
    )
    llm = LLMOpenAI(client=client, model_name="gpt-4o-mini")

    # 임베더 추가 (기존 my_test_02.py와 동일한 모델/차원 사용)
    embedder = EmbedderOpenAI(
        client=client,
        model_name="text-embedding-3-large", 
        dim=3072,
    )
    # 3. BuilderArguments 설정 (make_community_summary=True 여야 커뮤니티 요약기가 작동합니다)
    builder_settings = BuilderArguments(
        make_community_summary=True,
    )
    # 4. KnowledgeGraph 인스턴스 생성 (embedder 추가!)
    knowledge_graph = KnowledgeGraph(
        llm=llm,
        embedder=embedder, # <--- 이 부분이 추가되어야 합니다
        builder_settings=builder_settings,
    )
    # 5. 커뮤니티 탐색 (Leiden Clustering) 및 요약 실행
    # (이미 커뮤니티가 있다면 덮어씁니다)
    print("Leiden 알고리즘으로 커뮤니티 탐색 및 요약을 시작합니다. 잠시만 기다려주세요...")
    await knowledge_graph.reindex_community()
    
    # 6. 결과 확인
    community_ids = await knowledge_graph.index.community_kv_storage.all_keys()
    summary_ids = await knowledge_graph.index.community_summary_kv_storage.all_keys()
    
    print("\n==================================================")
    print(f"탐색 완료! 총 {len(community_ids)}개의 커뮤니티가 발견되었습니다.")
    print(f"생성된 커뮤니티 요약: {len(summary_ids)}개")
    print("==================================================\n")
    # (선택) 첫 번째 커뮤니티 요약 내용 출력해보기
    if summary_ids:
        first_summary_id = summary_ids[0]
        first_summary = await knowledge_graph.index.community_summary_kv_storage.get_by_id(first_summary_id)
        
        if first_summary:
                print("[ 첫 번째 커뮤니티 요약 샘플 ]")
                print(first_summary)  # <--- 그냥 변수 자체를 출력합니다!
if __name__ == "__main__":
    asyncio.run(main())