import networkx as nx
from graspologic_native import hierarchical_leiden
from collections import defaultdict
from typing import Any, Dict, List

from ragu.graph.types import Community

# =====================================================================
# [1단계] 기존 Knowledge Graph에서 Entity와 Relation 데이터 가져오기
# (이전에 만든 knowledge_graph 인스턴스가 이미 존재한다고 가정합니다)
# =====================================================================
print("1. 저장소에서 Entity와 Relation을 불러옵니다...")
entities = await knowledge_graph.index.graph_backend.get_all_nodes()
relations = await knowledge_graph.index.graph_backend.get_all_edges()

print(f" -> Entities 개수: {len(entities)}")
print(f" -> Relations 개수: {len(relations)}")

# =====================================================================
# [2단계] NetworkX 그래프(Undirected Graph) 구성
# =====================================================================
print("\n2. NetworkX 그래프를 구성합니다...")
graph = nx.Graph()
entity_by_id: Dict[str, Any] = {}
relation_by_id: Dict[str, Any] = {}

# 엔티티를 그래프의 노드(Node)로 추가
for entity in entities:
    if not entity.id:
        continue
    entity.clusters = []  # 기존 클러스터 정보 초기화
    entity_by_id[entity.id] = entity
    graph.add_node(entity.id)

# 릴레이션을 그래프의 엣지(Edge)로 추가
for relation in relations:
    if not relation.id:
        continue
    # 주체(subject)나 객체(object)가 누락된 릴레이션은 무시
    if relation.subject_id not in entity_by_id or relation.object_id not in entity_by_id:
        continue
    relation_by_id[relation.id] = relation
    graph.add_edge(relation.subject_id, relation.object_id, relation_id=relation.id)

print(f" -> 구성된 노드(Node) 수: {graph.number_of_nodes()}")
print(f" -> 구성된 엣지(Edge) 수: {graph.number_of_edges()}")

# =====================================================================
# [3단계] Graspologic의 Hierarchical Leiden 알고리즘 실행
# =====================================================================
print("\n3. Hierarchical Leiden 알고리즘으로 군집(Community)을 찾습니다...")

# Leiden 알고리즘에 맞게 엣지 포맷 변경 (출발노드, 도착노드, 가중치 1.0)
edges_for_leiden = [
    (str(u), str(v), 1.0)
    for u, v in graph.edges()
]

# (참고) RAGU 기본값: max_cluster_size=10, resolution=1.0
raw_community_mapping = hierarchical_leiden(
    edges_for_leiden,
    starting_communities=None,
    max_cluster_size=10, 
    seed=42,             
    resolution=1.0,
    randomness=0.001,
    use_modularity=True,
    iterations=1
)

print(f" -> Leiden 실행 완료! 결과 파트 개수: {len(raw_community_mapping)}")

# =====================================================================
# [4단계] Leiden 결과를 RAGU의 Community 구조로 변환
# =====================================================================
print("\n4. 매핑 결과를 파싱하여 계층형 커뮤니티 구조를 만듭니다...")

def _extract_mapping_item(item: Any) -> tuple[str, int, int]:
    # graspologic_native 버전에 따라 반환 타입이 다를 수 있어 안전하게 파싱하는 헬퍼 함수
    if hasattr(item, "node") and hasattr(item, "cluster") and hasattr(item, "level"):
        return str(item.node), int(item.cluster), int(item.level)
    if isinstance(item, dict):
        return str(item["node"]), int(item["cluster"]), int(item["level"])
    if isinstance(item, (tuple, list)) and len(item) >= 3:
        return str(item[0]), int(item[1]), int(item[2])
    raise TypeError(f"Unsupported item: {item!r}")

# clusters[level][cluster_id] = {"entity_ids": set(), "relation_ids": set()}
clusters = defaultdict(lambda: defaultdict(lambda: {"entity_ids": set(), "relation_ids": set()}))
node_membership = defaultdict(set)

# 1) 노드를 커뮤니티에 할당
for part in raw_community_mapping:
    node_id, cluster_id, level = _extract_mapping_item(part)
    node = entity_by_id.get(node_id)
    if node is None:
        continue

    node.clusters.append({"level": level, "cluster_id": cluster_id})
    clusters[level][cluster_id]["entity_ids"].add(node_id)
    node_membership[node_id].add((level, cluster_id))

# 2) 엣지(릴레이션)를 커뮤니티에 할당 (양쪽 노드가 모두 속한 교집합 커뮤니티에만 배정)
for relation in relation_by_id.values():
    common = node_membership[relation.subject_id].intersection(
        node_membership[relation.object_id]
    )
    for level, cluster_id in common:
        clusters[level][cluster_id]["relation_ids"].add(relation.id)

# 3) 최종 Community 객체 리스트 생성
final_communities: List[Community] = []
for level in sorted(clusters.keys()):
    for cluster_id in sorted(clusters[level].keys()):
        payload = clusters[level][cluster_id]
        
        community_entities = [
            entity_by_id[node_id]
            for node_id in sorted(payload["entity_ids"])
            if node_id in entity_by_id
        ]
        community_relations = [
            relation_by_id[rel_id]
            for rel_id in sorted(payload["relation_ids"])
            if rel_id in relation_by_id
        ]
        
        final_communities.append(
            Community(
                level=level,
                cluster_id=cluster_id,
                entities=community_entities,
                relations=community_relations,
            )
        )

print(f" -> 성공적으로 {len(final_communities)}개의 Community 객체가 생성되었습니다!")

# =====================================================================
# [5단계] 결과 출력 및 검증
# =====================================================================
print("\n[ 완성된 커뮤니티 샘플 확인 ]")
for i, comm in enumerate(final_communities[:3]): # 앞의 3개만 샘플 출력
    print(f"\n--- 커뮤니티 #{i+1} ---")
    print(f"Level: {comm.level} | Cluster ID: {comm.cluster_id}")
    print(f"소속 Entity 수: {len(comm.entities)}")
    print(f"소속 Relation 수: {len(comm.relations)}")
    if comm.entities:
        sample_entities = [e.entity_name for e in comm.entities[:5]]
        print(f"샘플 Entities: {sample_entities}")
