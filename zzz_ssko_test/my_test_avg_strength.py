import os
import sys

# 프로젝트 루트를 sys.path에 추가하여 ragu 모듈을 임포트할 수 있게 합니다.
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from ragu.graph.types import Relation
from ragu.graph.knowledge_graph import default_merge_relations_policy

def main():
    print("--- Testing avg_strength merge logic ---")
    
    # 동일한 ID를 가지는 (즉, 병합 대상인) 3개의 Relation 인스턴스를 생성합니다.
    # 각기 다른 relation_strength (예: 2, 5, 8) 를 부여합니다.
    rel1 = Relation(
        id="rel-same-id-123",
        subject_id="ent-1",
        object_id="ent-2",
        subject_name="Step-mother",
        object_name="Step-sisters",
        relation_type="MEMBER_OF",
        description="First relation observation.",
        relation_strength=2.0,
        source_chunk_id=["chunk-1"]
    )
    
    rel2 = Relation(
        id="rel-same-id-123",
        subject_id="ent-1",
        object_id="ent-2",
        subject_name="Step-mother",
        object_name="Step-sisters",
        relation_type="MEMBER_OF",
        description="Second relation observation.",
        relation_strength=5.0,
        source_chunk_id=["chunk-2"]
    )
    
    rel3 = Relation(
        id="rel-same-id-123",
        subject_id="ent-1",
        object_id="ent-2",
        subject_name="Step-mother",
        object_name="Step-sisters",
        relation_type="MEMBER_OF",
        description="Third relation observation.",
        relation_strength=8.0,
        source_chunk_id=["chunk-3"]
    )
    
    relations_to_merge = [rel1, rel2, rel3]
    
    print("\n[Input Relations]")
    for r in relations_to_merge:
        print(f" - Strength: {r.relation_strength}, Chunks: {r.source_chunk_id}")
        
    # 병합 함수 호출
    merged_relation = default_merge_relations_policy(relations_to_merge)
    
    print("\n[Merged Relation Result]")
    print(f" ID: {merged_relation.id}")
    print(f" Description: {merged_relation.description}")
    print(f" Relation Strength: {merged_relation.relation_strength} (Expected: (2+5+8)/3 = 5.0)")
    print(f" Source Chunks: {merged_relation.source_chunk_id}")

if __name__ == "__main__":
    main()
